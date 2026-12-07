function Hero() {
  return (
    <section
      id="home"
      className="bg-gradient-to-b from-indigo-50 to-white py-20 text-center"
    >
      <div className="mx-auto max-w-3xl px-6">
        <h1 className="mb-4 text-4xl font-extrabold text-gray-900 md:text-5xl">
          Build faster with <span className="text-indigo-600">Nova</span>
        </h1>
        <p className="mb-8 text-lg text-gray-600">
          A modern, responsive starter experience that helps you ship beautiful
          products in record time.
        </p>
        <a
          href="#features"
          className="inline-block rounded-lg bg-indigo-600 px-8 py-3 font-semibold text-white transition hover:bg-indigo-700"
        >
          Get Started
        </a>
      </div>
    </section>
  );
}

export default Hero;
