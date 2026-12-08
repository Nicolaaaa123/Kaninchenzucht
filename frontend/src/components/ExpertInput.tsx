import { SWISS_EXPERTS } from "../data/experts";

interface ExpertInputProps {
  id: string;
  value: string;
  onChange: (value: string) => void;
}

/** Eingabefeld für den Experten mit Vorschlägen aus der Expertenliste;
 * andere Namen lassen sich frei eintippen. */
export function ExpertInput({ id, value, onChange }: ExpertInputProps) {
  return (
    <>
      <input
        id={id}
        type="text"
        list={`${id}-options`}
        autoComplete="off"
        placeholder="Name wählen oder eintippen"
        value={value}
        onChange={(e) => onChange(e.target.value)}
      />
      <datalist id={`${id}-options`}>
        {SWISS_EXPERTS.map((x) => (
          <option key={x.name} value={x.name} label={x.place} />
        ))}
      </datalist>
    </>
  );
}
