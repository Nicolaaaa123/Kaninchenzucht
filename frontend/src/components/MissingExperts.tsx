import { useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client";
import type { ExpertEvaluationRef } from "../api/types";
import { animalLabel } from "../utils/animalLabel";
import { ExpertInput } from "./ExpertInput";

/** Bewertungskarten ohne Experten-Angabe -- direkt hier nachtragen. */
export function MissingExperts({ rows, onSaved }: { rows: ExpertEvaluationRef[]; onSaved: () => void }) {
  const [values, setValues] = useState<Record<string, string>>({});
  const [savingId, setSavingId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function save(row: ExpertEvaluationRef) {
    const name = (values[row.evaluation_id] ?? "").trim();
    if (!name) return;
    setSavingId(row.evaluation_id);
    setError(null);
    try {
      await api.evaluations.setExpert(row.animal_id, row.evaluation_id, name);
      onSaved();
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setSavingId(null);
    }
  }

  if (rows.length === 0) return null;

  return (
    <div className="card section">
      <h2>Ohne Experte ({rows.length})</h2>
      <p className="hint" style={{ marginBottom: 12 }}>
        Diese Karten haben noch keinen Experten. Wähle den Namen und speichere — der Rest der Karte bleibt
        unverändert.
      </p>
      {error && <div className="error-banner">{error}</div>}
      {rows.map((row) => (
        <div key={row.evaluation_id} style={{ marginBottom: 14 }}>
          <div style={{ marginBottom: 4 }}>
            <Link to={`/tiere/${row.animal_id}`}>
              {animalLabel({ chip_number: row.animal_chip_number, name: row.animal_name })}
            </Link>
            <span className="hint">
              {" "}
              · {row.evaluated_on}
              {row.show_name ? ` · ${row.show_name}` : ""}
              {row.total_score != null ? ` · ${row.total_score} Pkt.` : ""}
            </span>
          </div>
          <form
            className="toolbar"
            style={{ marginBottom: 0 }}
            onSubmit={(e) => {
              e.preventDefault();
              save(row);
            }}
          >
            <div style={{ flex: 1 }}>
              <ExpertInput
                id={`missing-${row.evaluation_id}`}
                value={values[row.evaluation_id] ?? ""}
                onChange={(v) => setValues((prev) => ({ ...prev, [row.evaluation_id]: v }))}
              />
            </div>
            <button className="btn" type="submit" disabled={savingId === row.evaluation_id}>
              Speichern
            </button>
          </form>
        </div>
      ))}
    </div>
  );
}
