from __future__ import annotations

import argparse
from pathlib import Path

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Subset
from torchvision import datasets, models, transforms


def train_model(
    data_dir: Path,
    output_path: Path,
    epochs: int,
    batch_size: int,
    learning_rate: float,
    freeze_backbone: bool,
    val_split: float,
) -> None:
    if not data_dir.exists():
        raise FileNotFoundError(f"data directory not found: {data_dir}")

    base_dataset = datasets.ImageFolder(root=str(data_dir))
    if len(base_dataset.classes) < 2:
        raise ValueError("dataset must contain at least 2 classes (fake/real)")

    train_transform = transforms.Compose([
        transforms.Resize((256, 256)),
        transforms.RandomHorizontalFlip(),
        transforms.ColorJitter(brightness=0.2, contrast=0.2),
        transforms.RandomResizedCrop(224, scale=(0.8, 1.0)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])

    val_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])

    train_base_dataset = datasets.ImageFolder(root=str(data_dir), transform=train_transform)
    val_base_dataset = datasets.ImageFolder(root=str(data_dir), transform=val_transform)

    num_samples = len(base_dataset)
    val_size = max(1, int(num_samples * val_split))
    train_size = num_samples - val_size
    if train_size <= 0:
        raise ValueError("dataset too small for selected validation split")

    generator = torch.Generator().manual_seed(42)
    indices = torch.randperm(num_samples, generator=generator).tolist()
    train_indices = indices[:train_size]
    val_indices = indices[train_size:]

    train_dataset = Subset(train_base_dataset, train_indices)
    val_dataset = Subset(val_base_dataset, val_indices)

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, num_workers=0)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, num_workers=0)

    weights = models.ResNet50_Weights.DEFAULT
    model = models.resnet50(weights=weights)
    in_features = model.fc.in_features
    model.fc = nn.Linear(in_features, len(base_dataset.classes))

    if freeze_backbone:
        for name, param in model.named_parameters():
            if not name.startswith("fc."):
                param.requires_grad = False

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model.to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = optim.AdamW(filter(lambda p: p.requires_grad, model.parameters()), lr=learning_rate)

    best_val_acc = 0.0
    best_state = None

    for epoch in range(1, epochs + 1):
        model.train()
        running_loss = 0.0
        correct = 0
        total = 0

        for images, labels in train_loader:
            images = images.to(device)
            labels = labels.to(device)

            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()

            running_loss += loss.item() * labels.size(0)
            _, predicted = torch.max(outputs, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()

        train_loss = running_loss / total
        train_acc = correct / total

        model.eval()
        val_correct = 0
        val_total = 0

        with torch.no_grad():
            for images, labels in val_loader:
                images = images.to(device)
                labels = labels.to(device)
                outputs = model(images)
                _, predicted = torch.max(outputs, 1)
                val_total += labels.size(0)
                val_correct += (predicted == labels).sum().item()

        val_acc = val_correct / max(val_total, 1)

        print(
            f"Epoch {epoch}/{epochs} | "
            f"train_loss={train_loss:.4f} train_acc={train_acc:.4f} val_acc={val_acc:.4f}"
        )

        if val_acc > best_val_acc:
            best_val_acc = val_acc
            best_state = {
                "state_dict": model.state_dict(),
                "class_to_idx": base_dataset.class_to_idx,
                "val_accuracy": best_val_acc,
            }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    if best_state is None:
        best_state = {
            "state_dict": model.state_dict(),
            "class_to_idx": base_dataset.class_to_idx,
            "val_accuracy": best_val_acc,
        }

    torch.save(best_state, output_path)
    print(f"Saved best model to {output_path}")
    print(f"Best validation accuracy: {best_val_acc:.4f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train ResNet50 for fake/real news image classification")
    parser.add_argument("--data-dir", type=Path, required=True, help="dataset root with class folders")
    parser.add_argument("--output", type=Path, default=Path("models/resnet_fake_news.pth"), help="output weights path")
    parser.add_argument("--epochs", type=int, default=6)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--val-split", type=float, default=0.2)
    parser.add_argument("--freeze-backbone", action="store_true")

    args = parser.parse_args()

    train_model(
        data_dir=args.data_dir,
        output_path=args.output,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.lr,
        freeze_backbone=args.freeze_backbone,
        val_split=args.val_split,
    )
