import Header from "./components/Header";
import Hero from "./components/Hero";
import Card from "./components/Card";
import Contact from "./components/Contact";

const features = [
  {
    icon: "fa-solid fa-rocket",
    title: "Fast Performance",
    description:
      "Optimized for speed so your users never have to wait for the page to load.",
  },
  {
    icon: "fa-solid fa-wand-magic-sparkles",
    title: "Easy to Use",
    description:
      "An intuitive interface that lets anyone get started without a steep learning curve.",
  },
  {
    icon: "fa-solid fa-mobile-screen",
    title: "Modern Design",
    description:
      "A clean, responsive layout that looks great on desktop, tablet and mobile.",
  },
];

function App() {
  return (
    <div className="min-h-screen bg-gray-50 text-gray-800">
      <Header />
      <Hero />

      <section id="features" className="bg-gray-50 py-16">
        <div className="mx-auto max-w-6xl px-6">
          <h2 className="mb-10 text-center text-3xl font-bold text-gray-900 md:text-4xl">
            Features
          </h2>
          <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 md:grid-cols-3">
            {features.map((feature) => (
              <Card
                key={feature.title}
                icon={feature.icon}
                title={feature.title}
                description={feature.description}
              />
            ))}
          </div>
        </div>
      </section>

      <Contact />

      <footer className="bg-gray-900 py-6 text-center text-sm text-gray-400">
        &copy; {new Date().getFullYear()} Nova. All rights reserved.
      </footer>
    </div>
  );
}

export default App;
