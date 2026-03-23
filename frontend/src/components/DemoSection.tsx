import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { FileText, Link as LinkIcon, Image as ImageIcon, AlertTriangle, CheckCircle2, Loader2 } from "lucide-react";

type InputMode = "text" | "url" | "image";

type AnalysisResult = {
  verdict: "real" | "fake";
  confidence: number;
  score: number;
  details?: {
    source?: string;
  };
};

const DemoSection = () => {
  const [newsText, setNewsText] = useState("");
  const [newsUrl, setNewsUrl] = useState("");
  const [newsImage, setNewsImage] = useState<File | null>(null);
  const [inputMode, setInputMode] = useState<InputMode>("text");
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);

  const canAnalyze =
    (inputMode === "text" && newsText.trim().length > 0) ||
    (inputMode === "url" && newsUrl.trim().length > 0) ||
    (inputMode === "image" && newsImage !== null);

  const handleAnalyze = async () => {
    if (!canAnalyze) return;
    
    setIsAnalyzing(true);
    setResult(null);

    try {
      let response: Response;

      if (inputMode === "image") {
        const formData = new FormData();
        if (newsImage) {
          formData.append("file", newsImage);
        }
        response = await fetch("http://localhost:8000/api/analyze-image", {
          method: "POST",
          body: formData,
        });
      } else {
        response = await fetch("http://localhost:8000/api/analyze", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            text: inputMode === "text" ? newsText : null,
            url: inputMode === "url" ? newsUrl : null,
          }),
        });
      }

      if (!response.ok) {
        throw new Error("Analysis failed");
      }

      const data = await response.json();
      setResult({
        verdict: data.verdict,
        confidence: data.confidence,
        score: data.score,
        details: data.details,
      });
    } catch (error) {
      console.error("Analysis error:", error);
      alert("Backend is not available. Please start the backend server with: cd backend && python main.py");
    } finally {
      setIsAnalyzing(false);
    }
  };

  const reset = () => {
    setNewsText("");
    setNewsUrl("");
    setNewsImage(null);
    setResult(null);
  };

  return (
    <section id="demo" className="py-24 relative">
      <div className="absolute inset-0 grid-dots opacity-10" />
      <div className="container mx-auto px-6 relative z-10">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <span className="text-sm font-mono text-primary uppercase tracking-widest">Interactive</span>
          <h2 className="text-4xl md:text-5xl font-bold mt-3">Try the Demo</h2>
          <p className="text-muted-foreground mt-4 max-w-lg mx-auto">Analyze text, URL, or image to check fake news likelihood.</p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="max-w-3xl mx-auto"
        >
          <div className="glass rounded-2xl p-8">
            {/* Input mode toggle */}
            <div className="grid grid-cols-2 gap-2 mb-6 p-1 bg-muted/30 rounded-lg">
              <button
                onClick={() => setInputMode("text")}
                className={`flex-1 flex items-center justify-center gap-2 px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                  inputMode === "text" ? "bg-primary text-primary-foreground" : "text-muted-foreground hover:text-foreground"
                }`}
              >
                <FileText className="w-4 h-4" />
                Text Input
              </button>
              <button
                onClick={() => setInputMode("url")}
                className={`flex-1 flex items-center justify-center gap-2 px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                  inputMode === "url" ? "bg-primary text-primary-foreground" : "text-muted-foreground hover:text-foreground"
                }`}
              >
                <LinkIcon className="w-4 h-4" />
                URL Input
              </button>
              <button
                onClick={() => setInputMode("image")}
                className={`flex-1 flex items-center justify-center gap-2 px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                  inputMode === "image" ? "bg-primary text-primary-foreground" : "text-muted-foreground hover:text-foreground"
                }`}
              >
                <ImageIcon className="w-4 h-4" />
                Image Input
              </button>
            </div>

            {/* Text or URL input */}
            {inputMode === "text" ? (
              <div className="mb-8">
                <label className="flex items-center gap-2 text-sm font-medium mb-2">
                  <FileText className="w-4 h-4 text-primary" />
                  News Article Text
                </label>
                <textarea
                  value={newsText}
                  onChange={(e) => setNewsText(e.target.value)}
                  placeholder="Paste a news headline or article here..."
                  rows={6}
                  className="w-full bg-muted/50 border border-border rounded-lg px-4 py-3 text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary/50 resize-none font-mono text-sm"
                />
              </div>
            ) : inputMode === "url" ? (
              <div className="mb-8">
                <label className="flex items-center gap-2 text-sm font-medium mb-2">
                  <LinkIcon className="w-4 h-4 text-accent" />
                  News Article URL
                </label>
                <input
                  type="url"
                  value={newsUrl}
                  onChange={(e) => setNewsUrl(e.target.value)}
                  placeholder="https://example.com/news-article"
                  className="w-full bg-muted/50 border border-border rounded-lg px-4 py-3 text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-accent/50 font-mono text-sm"
                />
              </div>
            ) : inputMode === "image" ? (
              <div className="mb-8">
                <label className="flex items-center gap-2 text-sm font-medium mb-2">
                  <ImageIcon className="w-4 h-4 text-primary" />
                  Upload News Image
                </label>
                <input
                  type="file"
                  accept="image/*"
                  onChange={(e) => setNewsImage(e.target.files?.[0] ?? null)}
                  className="w-full bg-muted/50 border border-border rounded-lg px-4 py-3 text-foreground file:mr-4 file:rounded-md file:border-0 file:bg-primary file:px-3 file:py-1.5 file:text-primary-foreground"
                />
                {newsImage && <p className="text-xs text-muted-foreground mt-2">Selected: {newsImage.name}</p>}
              </div>
            ) : (
              <div className="mb-8" />
            )}

            {/* Actions */}
            <div className="flex gap-3">
              <button
                onClick={handleAnalyze}
                disabled={!canAnalyze || isAnalyzing}
                className="flex-1 flex items-center justify-center gap-2 px-6 py-3 rounded-lg bg-gradient-primary font-semibold text-primary-foreground disabled:opacity-40 disabled:cursor-not-allowed hover:opacity-90 transition-opacity"
              >
                {isAnalyzing ? <Loader2 className="w-5 h-5 animate-spin" /> : <Loader2 className="w-5 h-5 opacity-0" />}
                {isAnalyzing ? "Analyzing..." : "Analyze"}
              </button>
              <button onClick={reset} className="px-6 py-3 rounded-lg border border-border bg-secondary/50 font-medium text-secondary-foreground hover:bg-secondary transition-colors">
                Reset
              </button>
            </div>

            {/* Result */}
            <AnimatePresence>
              {result && (
                <motion.div
                  initial={{ opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: "auto" }}
                  exit={{ opacity: 0, height: 0 }}
                  className="mt-8 overflow-hidden"
                >
                  <div className={`rounded-xl p-6 border ${result.verdict === "fake" ? "border-destructive/30 bg-destructive/5" : "border-primary/30 bg-primary/5"}`}>
                    <div className="flex items-center gap-3 mb-4">
                      {result.verdict === "fake" ? (
                        <AlertTriangle className="w-8 h-8 text-destructive" />
                      ) : (
                        <CheckCircle2 className="w-8 h-8 text-primary" />
                      )}
                      <div>
                        <div className={`text-2xl font-bold ${result.verdict === "fake" ? "text-destructive" : "text-primary"}`}>
                          {result.verdict === "fake" ? "Likely Fake" : "Likely Real"}
                        </div>
                        <div className="text-sm text-muted-foreground">Confidence: {result.confidence}%</div>
                      </div>
                    </div>

                    <div className="bg-muted/30 rounded-lg p-4">
                      <div className="text-xs font-mono text-muted-foreground mb-1">Analysis Score</div>
                      <div className="text-xl font-bold font-mono">{result.score}%</div>
                      <div className="mt-2 h-2 rounded-full bg-muted overflow-hidden">
                        <div className="h-full rounded-full bg-gradient-primary transition-all" style={{ width: `${result.score}%` }} />
                      </div>
                    </div>

                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        </motion.div>
      </div>
    </section>
  );
};

export default DemoSection;
