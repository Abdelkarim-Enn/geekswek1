function Contact() {
  return (
    <section id="contact" className="bg-indigo-600 py-16">
      <div className="mx-auto max-w-3xl px-6 text-center text-white">
        <h2 className="mb-4 text-3xl font-bold md:text-4xl">Contact Us</h2>
        <p className="mb-8 text-indigo-100">
          Have a question or want to work with us? Send us a message and we will
          get back to you shortly.
        </p>

        <form
          className="mx-auto flex max-w-md flex-col gap-4 sm:flex-row"
          onSubmit={(event) => event.preventDefault()}
        >
          <input
            type="email"
            placeholder="Your email"
            className="w-full rounded-lg px-4 py-3 text-gray-800 outline-none"
          />
          <button
            type="submit"
            className="rounded-lg bg-white px-6 py-3 font-semibold text-indigo-600 transition hover:bg-indigo-50"
          >
            Send
          </button>
        </form>
      </div>
    </section>
  );
}

export default Contact;
