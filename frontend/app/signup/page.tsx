"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { registerUser, loginUser } from "../../lib/api";
import { Sparkles, User, Mail, Lock, ArrowRight } from "lucide-react";

export default function SignupPage() {
  const router = useRouter();

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSignup(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      await registerUser({ name, email, password });

      const data = await loginUser(email, password);

      localStorage.setItem("aura_token", data.access_token);

      router.push("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Signup failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen bg-[#080B14] flex items-center justify-center p-6">
      <div className="w-full max-w-md">

        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-14 h-14 rounded-2xl bg-violet-600 mb-4">
            <Sparkles className="text-white" size={28} />
          </div>

          <h1 className="text-3xl font-bold text-white">AURA</h1>

          <p className="text-gray-400 mt-2">
            Start building a smarter routine.
          </p>
        </div>

        <div className="bg-[#111827] border border-gray-800 rounded-2xl p-8">

          <h2 className="text-2xl font-semibold text-white">
            Create Account
          </h2>

          <p className="text-gray-400 text-sm mt-2 mb-6">
            Join AURA and start achieving your goals.
          </p>

          <form onSubmit={handleSignup} className="space-y-4">

            <div>
              <label className="text-sm text-gray-300">Full Name</label>

              <div className="flex items-center mt-2 bg-[#080B14] border border-gray-700 rounded-xl px-4">
                <User size={18} className="text-gray-500" />

                <input
                  type="text"
                  placeholder="Your name"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  required
                  className="w-full bg-transparent p-3 text-white outline-none"
                />
              </div>
            </div>

            <div>
              <label className="text-sm text-gray-300">Email Address</label>

              <div className="flex items-center mt-2 bg-[#080B14] border border-gray-700 rounded-xl px-4">
                <Mail size={18} className="text-gray-500" />

                <input
                  type="email"
                  placeholder="you@example.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                  className="w-full bg-transparent p-3 text-white outline-none"
                />
              </div>
            </div>

            <div>
              <label className="text-sm text-gray-300">Password</label>

              <div className="flex items-center mt-2 bg-[#080B14] border border-gray-700 rounded-xl px-4">
                <Lock size={18} className="text-gray-500" />

                <input
                  type="password"
                  placeholder="Create a password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                  minLength={8}
                  className="w-full bg-transparent p-3 text-white outline-none"
                />
              </div>
            </div>

            {error && (
              <p className="text-red-400 text-sm">{error}</p>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full flex items-center justify-center gap-2 bg-violet-600 hover:bg-violet-700 disabled:opacity-60 text-white font-medium p-3 rounded-xl transition"
            >
              {loading ? "Creating Account..." : "Create Account"}
              {!loading && <ArrowRight size={18} />}
            </button>

          </form>

          <p className="text-center text-gray-400 text-sm mt-6">
            Already have an account?{" "}
            <Link href="/login" className="text-violet-400 hover:text-violet-300">
              Sign In
            </Link>
          </p>

        </div>
      </div>
    </main>
  );
}
