import { useState } from "react";

export default function StarRating({ rating = 0, onChange, readOnly = false }) {
  const [hovered, setHovered] = useState(0);
  const displayRating = hovered || rating;

  return (
    <div
      role={readOnly ? "img" : "group"}
      aria-label={readOnly ? `${rating} de 5 estrelas` : "Selecione de uma a cinco estrelas"}
      className="flex items-center gap-1"
    >
      {Array.from({ length: 5 }, (_, index) => {
        const value = index + 1;
        const star = value <= displayRating ? "★" : "☆";
        if (readOnly) {
          return <span key={value} aria-hidden="true" className="text-xl text-amber-500">{star}</span>;
        }
        return (
          <button
            key={value}
            type="button"
            aria-label={`${value} ${value === 1 ? "estrela" : "estrelas"}`}
            aria-pressed={rating === value}
            onMouseEnter={() => setHovered(value)}
            onMouseLeave={() => setHovered(0)}
            onFocus={() => setHovered(value)}
            onBlur={() => setHovered(0)}
            onClick={() => onChange?.(value)}
            className="rounded px-0.5 text-3xl leading-none text-amber-500 focus-visible:outline focus-visible:outline-2 focus-visible:outline-teal-700"
          >
            {star}
          </button>
        );
      })}
    </div>
  );
}
