import { Sparkles, Target, Brain, TrendingUp } from "lucide-react";

function AuthLayout({ children }) {
  return (
    <div className="min-h-screen bg-[#F8F7FC] flex items-center justify-center p-4 md:p-8">
      <div className="w-full max-w-6xl min-h-[680px] bg-white rounded-[28px] shadow-xl shadow-purple-100/50 overflow-hidden grid md:grid-cols-2">

        <section className="relative overflow-hidden bg-gradient-to-br from-[#32106F] via-[#6425B9] to-[#9229D8] text-white p-8 md:p-12 flex flex-col justify-between">

          <div className="absolute w-80 h-80 rounded-full border border-white/10 -top-32 -right-32" />
          <div className="absolute w-96 h-96 rounded-full border border-white/10 -bottom-40 -left-32" />
          <div className="absolute w-64 h-64 rounded-full bg-purple-400/10 blur-3xl top-1/3 left-1/3" />

          <div className="relative z-10">
            <div className="flex items-center gap-3">
              <div className="w-11 h-11 rounded-xl bg-white/15 backdrop-blur flex items-center justify-center">
                <Sparkles size={25} />
              </div>
              <span className="text-2xl font-bold tracking-wide">AURA</span>
            </div>

            <div className="mt-20">
              <span className="inline-flex items-center gap-2 bg-white/10 border border-white/20 rounded-full px-4 py-2 text-xs font-medium">
                <span className="w-2 h-2 rounded-full bg-green-400" />
                YOUR PERSONAL AI AGENT
              </span>

              <h1 className="text-4xl md:text-5xl font-bold leading-tight mt-7">
                Turn your goals
                <br />
                into <span className="text-purple-200">reality.</span>
              </h1>

              <p className="text-purple-100/80 leading-7 mt-6 max-w-md">
                Plan smarter, stay focused, and achieve more with an AI
                assistant that learns and adapts to your progress.
              </p>
            </div>
          </div>

          <div className="relative z-10 space-y-4 mt-12">
            {[
              {
                icon: Target,
                title: "Smart Goal Planning",
                text: "Turn big ambitions into actionable tasks.",
              },
              {
                icon: Brain,
                title: "Adaptive Intelligence",
                text: "Learn from your progress and feedback.",
              },
              {
                icon: TrendingUp,
                title: "Progress Tracking",
                text: "Understand your growth and stay motivated.",
              },
            ].map((item) => (
              <div key={item.title} className="flex items-center gap-4">
                <div className="w-11 h-11 shrink-0 rounded-xl bg-white/10 flex items-center justify-center">
                  <item.icon size={21} />
                </div>
                <div>
                  <h3 className="font-semibold text-sm">{item.title}</h3>
                  <p className="text-xs text-purple-100/70 mt-1">{item.text}</p>
                </div>
              </div>
            ))}
          </div>

          <p className="relative z-10 text-xs text-purple-200/60 mt-10">
            © 2026 AURA. Built to help you achieve more.
          </p>
        </section>

        <section className="flex items-center justify-center p-7 sm:p-12 lg:p-16">
          <div className="w-full max-w-md">
            {children}
          </div>
        </section>

      </div>
    </div>
  );
}

export default AuthLayout;