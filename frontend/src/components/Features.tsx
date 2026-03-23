import { motion } from "framer-motion";
import { Globe, Brain, ShieldCheck, BarChart3, Zap, Layers } from "lucide-react";

const features = [
  {
    icon: Brain,
    title: "Deep Learning Core",
    description: "BERT transformer architecture for advanced text understanding and analysis.",
  },
  {
    icon: Globe,
    title: "URL Analysis",
    description: "Directly analyze news from URLs by fetching and processing content automatically.",
  },
  {
    icon: ShieldCheck,
    title: "Explainable AI",
    description: "Transparent predictions with confidence scores and detailed analysis.",
  },
  {
    icon: BarChart3,
    title: "Pattern Recognition",
    description: "Advanced linguistic pattern detection for identifying misinformation.",
  },
  {
    icon: Zap,
    title: "Fast Analysis",
    description: "Real-time text processing with instant results and high accuracy.",
  },
  {
    icon: Layers,
    title: "Batch Processing",
    description: "Analyze multiple articles simultaneously for efficient verification.",
  },
];

const Features = () => {
  return (
    <section id="features" className="py-24 bg-card/50">
      <div className="container mx-auto px-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <span className="text-sm font-mono text-accent uppercase tracking-widest">Capabilities</span>
          <h2 className="text-4xl md:text-5xl font-bold mt-3">Key Features</h2>
        </motion.div>

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6 max-w-5xl mx-auto">
          {features.map((feature, i) => (
            <motion.div
              key={feature.title}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: i * 0.1 }}
              className="glass rounded-xl p-6 group hover:border-primary/30 transition-all hover:glow-primary"
            >
              <div className="w-10 h-10 rounded-lg bg-primary/10 text-primary flex items-center justify-center mb-4 group-hover:bg-primary/20 transition-colors">
                <feature.icon className="w-5 h-5" />
              </div>
              <h3 className="font-semibold text-lg mb-2">{feature.title}</h3>
              <p className="text-sm text-muted-foreground leading-relaxed">{feature.description}</p>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
};

export default Features;
