import { useState } from "react";
import { describe, inputCls } from "./Field.jsx";

export default function PasswordInput({ id, error, ...props }) {
  const [show, setShow] = useState(false);

  return (
    <div className="relative">
      <input
        {...describe(id, error)}
        {...props}
        type={show ? "text" : "password"}
        className={`${inputCls} pr-16`}
      />

      <button
        type="button"
        onClick={() => setShow((prev) => !prev)}
        className="absolute inset-y-0 right-3 my-auto h-8 rounded-md px-2 text-sm font-medium text-mist outline-none hover:text-white focus-visible:ring-2 focus-visible:ring-glow"
      >
        {show ? "Hide" : "Show"}
      </button>
    </div>
  );
}

