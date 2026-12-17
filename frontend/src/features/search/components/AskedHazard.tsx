// Warns when the farmer's own question names a banned or restricted pesticide, whatever was found.
import { hazards } from "../safety";
import { HazardNote } from "./HazardNote";

export function AskedHazard({ question, crop }: { question: string; crop?: string }) {
  const found = hazards(question, crop || question);
  if (found.length === 0) return null;
  return (
    <div className="overflow-hidden rounded-xl">
      <HazardNote found={found} asked />
    </div>
  );
}
