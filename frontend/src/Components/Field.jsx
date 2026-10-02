export const inputCls =
  "w-full rounded-xl border border-line bg-panel px-4 py-3 text-white placeholder:text-mist/50 outline-none transition focus:border-glow focus:ring-4 focus:ring-glow/20 aria-[invalid=true]:border-[#FF8FA3]";

export const describe = (id, error) => ({
  id,
  "aria-invalid": !!error,
  "aria-describedby": error ? `${id}-error` : undefined,
});

export default function Field({ id, label, error, children }) {
  return (
    <div>
      <label
        htmlFor={id}
        className="mb-1.5 block text-sm font-medium text-white"
      >
        {label}
      </label>

      {children}

      {error && (
        <p
          id={`${id}-error`}
          className="mt-1.5 text-sm text-[#FF8FA3]"
        >
          {error}
        </p>
      )}
    </div>
  );
}