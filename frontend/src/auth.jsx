import { useState } from "react";
import { ArrowUpRight, Check, Layers3, Sparkles, Target } from "lucide-react";
import { request } from "./api";
import { ErrorMessage, SubmitButton } from "./forms";

export function Brand() {
  return <span className="brand"><span className="brand-mark"><Sparkles size={21} strokeWidth={1.9} /></span>AURA</span>;
}

export function SignIn({ onSignIn, initialNotice }) {
  const [signup, setSignup] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(initialNotice || "");

  async function submit(event) {
    event.preventDefault();
    const fields = new FormData(event.currentTarget);
    const email = fields.get("email").trim();
    const password = fields.get("password");
    const name = fields.get("name")?.trim();
    setError("");
    setBusy(true);
    try {
      if (signup) await request("/users", { method: "POST", body: { name, email, password } });
      const result = await request("/login", {
        method: "POST", body: new URLSearchParams({ username: email, password }),
      });
      onSignIn({ token: result.access_token, email, name: result.name || name || email.split("@")[0] });
    } catch (failure) {
      setError(failure.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="auth-page">
      <section className="auth-left">
        <Brand />
        <div className="auth-form">
          <h1>{signup ? "Make space for your goals." : "Welcome to AURA."}</h1>
          <p className="muted">{signup ? "Create an account to save your plans and progress." : "Sign in to pick up where you left off."}</p>
          <form className="form-stack" onSubmit={submit}>
            {signup && <label>Name<input name="name" autoComplete="name" maxLength={100} placeholder="Your name" required /></label>}
            <label>Email<input name="email" type="email" autoComplete="username" maxLength={255}
              placeholder="you@example.com" required /></label>
            <label>Password<input name="password" type="password" required
              minLength={signup ? 8 : undefined} autoComplete={signup ? "new-password" : "current-password"}
              placeholder={signup ? "At least 8 characters" : "Your password"} /></label>
            <ErrorMessage message={error} />
            <SubmitButton busy={busy}>{busy ? "Please wait…" : (signup ? "Create account" : "Sign in")}</SubmitButton>
          </form>
          <p className="auth-toggle">{signup ? "Already have an account?" : "New to AURA?"}{" "}
            <button type="button" className="text-button" disabled={busy} onClick={() => { setSignup(!signup); setError(""); }}>
              {signup ? "Sign in" : "Create an account"}
            </button>
          </p>
        </div>
      </section>
      <aside className="auth-preview">
        <div className="auth-preview-content">
          <span className="preview-icon"><Target size={26} /></span>
          <h2>Give your next goal a plan.</h2>
          <p>Break it into manageable sessions, see what worked, and carry that feedback into the next plan.</p>
          <div className="preview-card">
            <div className="preview-heading"><span><Layers3 size={17} /> Example plan</span><ArrowUpRight size={20} /></div>
            <h3>Learn the basics of Python</h3>
            <div className="preview-task"><span className="task-marker completed"><Check size={16} /></span>Map out what to learn</div>
            <div className="preview-task"><span className="task-marker planned"><span /></span>Work through the basics</div>
          </div>
        </div>
      </aside>
    </main>
  );
}
