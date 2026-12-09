
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { BrainCircuit, Mail, Lock, User, ArrowRight, LoaderCircle, Sparkles } from "lucide-react";
import toast from "react-hot-toast";
import api from "../api/axios";

export default function Auth({ signup = false }) {
  const navigate = useNavigate();

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setLoading(true);

    try {
      if (signup) {
        await api.post("/users", {
          name,
          email,
          password,
        });

        toast.success("Account created successfully!");
        navigate("/login");
      } else {
        const form = new URLSearchParams();
        form.append("username", email);
        form.append("password", password);

        const response = await api.post("/login", form, {
          headers: {
            "Content-Type": "application/x-www-form-urlencoded",
          },
        });

        localStorage.setItem(
          "aura_token",
          response.data.access_token
        );

        toast.success("Welcome to AURA!");
        navigate("/dashboard");
      }
    } catch (error) {
      const detail = error.response?.data?.detail;

      toast.error(
        typeof detail === "string"
          ? detail
          : "Request failed. Please check your details and backend."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen grid lg:grid-cols-2 bg-[#080c16]">
      <div className="hidden lg:flex flex-col justify-center p-16 bg-gradient-to-br from-violet-950 via-[#111827] to-[#080c16]">
        <div className="flex items-center gap-4 mb-12">
          <BrainCircuit size={48} className="text-violet-400" />
          <h1 className="text-5xl font-bold tracking-widest">
            AURA
          </h1>
        </div>

        <div className="text-violet-400 flex items-center gap-2 mb-5">
          <Sparkles size={20} />
          INTELLIGENT PERSONAL AI AGENT
        </div>

        <h2 className="text-5xl font-bold leading-tight">
          Your goals.
          <br />
          Your time.
          <br />
          <span className="text-violet-400">
            Your intelligent assistant.
          </span>
        </h2>

        <p className="text-slate-400 mt-6 text-lg max-w-lg">
          Plan smarter, manage tasks, adapt your schedule
          and improve through reinforcement learning.
        </p>

        <div className="grid grid-cols-2 gap-4 mt-12">
          {[
            "AI Goal Planning",
            "Adaptive Scheduling",
            "Reinforcement Learning",
            "Google Calendar",
          ].map((feature) => (
            <div
              key={feature}
              className="border border-violet-500/20 bg-white/5 rounded-xl p-4 text-sm"
            >
              {feature}
            </div>
          ))}
        </div>
      </div>

      <div className="flex items-center justify-center p-6">
        <div className="w-full max-w-md">
          <div className="flex items-center gap-3 mb-8">
            <BrainCircuit size={36} className="text-violet-400" />
            <span className="text-3xl font-bold">AURA</span>
          </div>

          <h2 className="text-3xl font-bold mb-2">
            {signup ? "Create your account" : "Welcome back"}
          </h2>

          <p className="text-slate-400 mb-8">
            {signup
              ? "Start your intelligent productivity journey."
              : "Sign in to your personal AI workspace."}
          </p>

          <form onSubmit={handleSubmit} className="space-y-5">
            {signup && (
              <div>
                <label className="text-sm text-slate-300">
                  Full name
                </label>

                <div className="flex items-center gap-3 mt-2 border border-slate-700 rounded-xl p-3 bg-[#111827]">
                  <User size={20} className="text-slate-400" />

                  <input
                    className="w-full bg-transparent"
                    placeholder="Enter your name"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    required
                  />
                </div>
              </div>
            )}

            <div>
              <label className="text-sm text-slate-300">
                Email address
              </label>

              <div className="flex items-center gap-3 mt-2 border border-slate-700 rounded-xl p-3 bg-[#111827]">
                <Mail size={20} className="text-slate-400" />

                <input
                  type="email"
                  className="w-full bg-transparent"
                  placeholder="Enter your email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                />
              </div>
            </div>

            <div>
              <label className="text-sm text-slate-300">
                Password
              </label>

              <div className="flex items-center gap-3 mt-2 border border-slate-700 rounded-xl p-3 bg-[#111827]">
                <Lock size={20} className="text-slate-400" />

                <input
                  type="password"
                  className="w-full bg-transparent"
                  placeholder="Enter your password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                />
              </div>
            </div>

            <button
              disabled={loading}
              className="w-full flex items-center justify-center gap-3 bg-violet-600 hover:bg-violet-500 rounded-xl p-4 font-semibold transition"
            >
              {loading ? (
                <LoaderCircle className="animate-spin" />
              ) : (
                <>
                  {signup ? "Create account" : "Sign in"}
                  <ArrowRight size={20} />
                </>
              )}
            </button>
          </form>

          <p className="text-slate-400 text-center mt-6">
            {signup ? "Already registered?" : "New to AURA?"}{" "}
            <Link
              to={signup ? "/login" : "/signup"}
              className="text-violet-400 font-medium"
            >
              {signup ? "Sign in" : "Create account"}
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
