function Card({ icon, title, description }) {
  return (
    <div className="flex flex-col items-center rounded-xl bg-white p-6 text-center shadow-lg transition hover:-translate-y-1 hover:shadow-xl">
      <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-full bg-indigo-100 text-2xl text-indigo-600">
        <i className={icon} />
      </div>
      <h3 className="mb-2 text-lg font-semibold text-gray-800">{title}</h3>
      <p className="text-sm text-gray-600">{description}</p>
    </div>
  );
}

export default Card;
