import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { User, Mail, Lock, ArrowRight, Sparkles } from "lucide-react";
import AuthLayout from "../components/AuthLayout";
import api from "../services/api";

function Signup() {
  const navigate = useNavigate();

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSignup = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      await api.post("/users", { name, email, password });

      const formData = new URLSearchParams();
      formData.append("username", email);
      formData.append("password", password);

      const response = await api.post("/login", formData, {
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
        },
      });

      localStorage.setItem("aura_token", response.data.access_token);
      navigate("/dashboard");
    } catch (err) {
      setError(err.response?.data?.detail || "Unable to create your account.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthLayout>
      <div className="mb-7">
        <div className="w-12 h-12 rounded-2xl bg-purple-50 text-purple-600 flex items-center justify-center mb-5">
          <Sparkles size={25} />
        </div>

        <p className="text-sm font-semibold text-purple-600 mb-2">
          GET STARTED
        </p>

        <h2 className="text-3xl font-bold text-gray-900 tracking-tight">
          Create your account
        </h2>

        <p className="text-gray-500 mt-3 text-sm leading-6">
          Build better habits and turn your goals into achievements.
        </p>
      </div>

      <form onSubmit={handleSignup} className="space-y-4">
        <div>
          <label className="block text-sm font-semibold text-gray-700 mb-2">
            Full name
          </label>

          <div className="flex items-center gap-3 border border-gray-200 rounded-xl px-4 focus-within:border-purple-500 focus-within:ring-4 focus-within:ring-purple-50 transition">
            <User size={19} className="text-gray-400" />

            <input
              type="text"
              placeholder="Enter your name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
              className="w-full py-3 text-sm outline-none bg-transparent"
            />
          </div>
        </div>

        <div>
          <label className="block text-sm font-semibold text-gray-700 mb-2">
            Email address
          </label>

          <div className="flex items-center gap-3 border border-gray-200 rounded-xl px-4 focus-within:border-purple-500 focus-within:ring-4 focus-within:ring-purple-50 transition">
            <Mail size={19} className="text-gray-400" />

            <input
              type="email"
              placeholder="name@example.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              className="w-full py-3 text-sm outline-none bg-transparent"
            />
          </div>
        </div>

        <div>
          <label className="block text-sm font-semibold text-gray-700 mb-2">
            Password
          </label>

          <div className="flex items-center gap-3 border border-gray-200 rounded-xl px-4 focus-within:border-purple-500 focus-within:ring-4 focus-within:ring-purple-50 transition">
            <Lock size={19} className="text-gray-400" />

            <input
              type="password"
              placeholder="Create a password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              minLength={8}
              className="w-full py-3 text-sm outline-none bg-transparent"
            />
          </div>
        </div>

        {error && (
          <p className="text-sm text-red-600 bg-red-50 p-3 rounded-lg">
            {error}
          </p>
        )}

        <button
          type="submit"
          disabled={loading}
          className="w-full flex items-center justify-center gap-3 bg-purple-600 hover:bg-purple-700 disabled:opacity-60 text-white font-semibold py-3.5 rounded-xl shadow-lg shadow-purple-200 transition duration-200"
        >
          {loading ? "Creating account..." : "Create Account"}
          {!loading && <ArrowRight size={19} />}
        </button>
      </form>

      <div className="mt-7 text-center">
        <p className="text-sm text-gray-500">
          Already have an account?{" "}
          <Link to="/login" className="text-purple-600 font-bold hover:text-purple-800">
            Sign in
          </Link>
        </p>
      </div>
    </AuthLayout>
  );
}

export default Signup;