import { useEffect, useId, useRef, useState, type DragEvent } from "react";
import { bytes } from "../lib/format";

interface UploadProps {
  file: File | null;
  onFile: (file: File | null) => void;
  disabled?: boolean;
  maxBytes?: number | null;
}

const ACCEPT = "image/png,image/jpeg,.png,.jpg,.jpeg";

/** Choix du fichier : aucune inference ici, seulement un apercu local non canonique. */
export function Upload({ file, onFile, disabled = false, maxBytes = null }: UploadProps) {
  const inputId = useId();
  const inputRef = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);
  const [preview, setPreview] = useState<string | null>(null);

  useEffect(() => {
    if (!file) {
      setPreview(null);
      return;
    }
    const url = URL.createObjectURL(file);
    setPreview(url);
    return () => URL.revokeObjectURL(url); // liberer l'apercu a chaque changement
  }, [file]);

  const pick = (candidate: File | undefined) => {
    if (!candidate || disabled) return;
    onFile(candidate);
  };

  const onDrop = (event: DragEvent<HTMLLabelElement>) => {
    event.preventDefault();
    setDragging(false);
    pick(event.dataTransfer.files[0]);
  };

  const tooLarge = file !== null && maxBytes !== null && file.size > maxBytes;

  return (
    <div className="space-y-3">
      <label
        htmlFor={inputId}
        onDragOver={(event) => {
          event.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={onDrop}
        className={`flex cursor-pointer flex-col items-center gap-1 rounded-md border border-dashed px-4 py-6 text-center transition-colors ${
          dragging ? "border-lumen bg-lumen/5" : "border-edge-strong hover:border-silver-dim"
        } ${disabled ? "pointer-events-none opacity-50" : ""}`}
      >
        <span className="font-semibold text-silver">Déposer une image</span>
        <span className="text-sm text-silver-dim">ou cliquer pour choisir un fichier PNG ou JPEG</span>
        <input
          id={inputId}
          ref={inputRef}
          type="file"
          accept={ACCEPT}
          className="sr-only"
          disabled={disabled}
          onChange={(event) => {
            pick(event.target.files?.[0]);
            event.target.value = "";
          }}
        />
      </label>

      {file ? (
        <div className="flex items-center gap-3">
          {preview ? (
            <img src={preview} alt="" className="size-14 rounded-sm border border-edge object-cover" />
          ) : null}
          <div className="min-w-0 flex-1 text-sm">
            <p className="truncate text-silver" title={file.name}>{file.name}</p>
            <p className="text-silver-dim">{bytes(file.size)}, aperçu local non analysé</p>
            {tooLarge ? <p className="text-alert">Au-delà de la limite publiée ({bytes(maxBytes!)}).</p> : null}
          </div>
          <button
            type="button"
            onClick={() => onFile(null)}
            disabled={disabled}
            className="rounded-md px-2 py-1 text-sm text-silver-dim hover:text-silver disabled:opacity-40"
          >
            Retirer
          </button>
        </div>
      ) : null}
    </div>
  );
}
