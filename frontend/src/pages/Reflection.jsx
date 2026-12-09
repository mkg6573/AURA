
import { useState } from "react";
import {
  Sparkles, BrainCircuit, TrendingUp,
  AlertTriangle, Lightbulb, LoaderCircle
} from "lucide-react";
import toast from "react-hot-toast";
import api from "../api/axios";

function ReflectionContent({ value }) {
  if (Array.isArray(value)) {
    return (
      <ul className="space-y-3">
        {value.map((item, index) => (
          <li key={index} className="flex gap-3">
            <span>•</span>
            <span>{String(item)}</span>
          </li>
        ))}
      </ul>
    );
  }

  return (
    <p className="whitespace-pre-wrap leading-relaxed">
      {value || "No information available."}
    </p>
  );
}

export default function Reflection() {
  const [reflection, setReflection] = useState(null);
  const [loading, setLoading] = useState(false);

  async function generateReflection() {
    setLoading(true);

    try {
      const response = await api.get("/reflection");
      setReflection(response.data);
      toast.success("Reflection request completed");
    } catch (error) {
      const detail = error.response?.data?.detail;

      toast.error(
        typeof detail === "string"
          ? detail
          : "Unable to generate reflection"
      );
    } finally {
      setLoading(false);
    }
  }

  const sections = [
    {
      title: "Performance Summary",
      key: "summary",
      icon: BrainCircuit,
      color: "text-violet-400",
    },
    {
      title: "Your Strengths",
      key: "strengths",
      icon: TrendingUp,
      color: "text-emerald-400",
    },
    {
      title: "Areas for Improvement",
      key: "weaknesses",
      icon: AlertTriangle,
      color: "text-amber-400",
    },
    {
      title: "AI Recommendations",
      key: "recommendation",
      icon: Lightbulb,
      color: "text-cyan-400",
    },
  ];

  return (
    <div className="aura-page">
      <div className="flex items-center gap-3 mb-3">
        <Sparkles size={32} className="text-violet-400" />
        <h1 className="text-3xl font-bold">AI Reflection</h1>
      </div>

      <p className="text-slate-400 mb-8">
        Understand your performance and discover ways to improve.
      </p>

      <div className="aura-card bg-gradient-to-br from-violet-950/50 to-[#111827]">
        <BrainCircuit size={48} className="text-violet-400 mb-5" />

        <h2 className="text-2xl font-bold mb-3">
          Learn from your experiences
        </h2>

        <p className="text-slate-400 max-w-2xl leading-relaxed">
          AURA analyzes your completed, failed and skipped tasks
          to identify patterns in your performance and recommend
          improvements for future planning.
        </p>

        <button
          onClick={generateReflection}
          disabled={loading}
          className="aura-button flex items-center gap-3 mt-6"
        >
          {loading ? (
            <>
              <LoaderCircle className="animate-spin" size={20} />
              Analyzing your performance...
            </>
          ) : (
            <>
              <Sparkles size={20} />
              Generate AI Reflection
            </>
          )}
        </button>
      </div>

      {!reflection && !loading && (
        <div className="aura-card mt-7 text-center py-12">
          <Sparkles
            size={42}
            className="text-slate-600 mx-auto mb-4"
          />

          <h3 className="text-xl font-semibold">
            Ready to reflect?
          </h3>

          <p className="text-slate-400 mt-3">
            Generate a reflection based on your recorded task outcomes.
          </p>
        </div>
      )}

      {reflection?.message && !reflection?.summary && (
        <div className="aura-card mt-7 text-slate-300">
          {reflection.message}
        </div>
      )}

      {reflection?.summary && (
        <div className="grid lg:grid-cols-2 gap-6 mt-7">
          {sections.map(({ title, key, icon: Icon, color }) => (
            <div className="aura-card" key={key}>
              <div className="flex items-center gap-3 mb-5">
                <Icon size={26} className={color} />
                <h2 className="text-xl font-bold">{title}</h2>
              </div>

              <div className="text-slate-300">
                <ReflectionContent value={reflection[key]} />
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
