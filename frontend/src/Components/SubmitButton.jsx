export default function SubmitButton({ busy, children }) {
  return (
    <button
      type="submit"
      disabled={busy}
      className="w-full cursor-pointer rounded-xl border py-3.5 font-semibold text-ink outline-none transition hover:brightness-110 focus-visible:ring-4 focus-visible:ring-amber/40 active:scale-[0.99] disabled:cursor-not-allowed disabled:opacity-60"
    >
      {busy ? "Please wait…" : children}
    </button>
  );
}

