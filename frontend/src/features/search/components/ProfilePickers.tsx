import { UI, displayName } from "../../../i18n/names";
import { getStrings } from "../../../i18n/strings";
import { useLang } from "../../../i18n/useLang";
import { useResource } from "../../../lib/useResource";
import { getOptions } from "../api";
import type { Profile } from "../types";

interface ProfilePickersProps {
  profile: Profile;
  onChange: (profile: Profile) => void;
}

const SELECT =
  "block w-full min-w-0 max-w-full truncate rounded-lg border border-[var(--border)] bg-[var(--card)] text-[var(--text)] text-sm p-2.5 focus:outline-none focus:border-[var(--accent)]";

export function ProfilePickers({ profile, onChange }: ProfilePickersProps) {
  const { lang } = useLang();
  const s = getStrings(lang);
  const { data, failed, retry } = useResource(getOptions);

  if (failed) {
    return (
      <p lang={lang} className="text-sm text-[var(--text-muted)]">
        {s.search.optionsFailed}{" "}
        <button type="button" onClick={retry} className="font-bold underline cursor-pointer">
          {s.common.retry}
        </button>
      </p>
    );
  }

  return (
    <details lang={lang} open={Boolean(profile.districtId || profile.cropId) || undefined}>
      <summary className="cursor-pointer text-sm font-bold text-[var(--text)] underline underline-offset-4">
        {UI[lang].filter}
      </summary>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-3">
      <label className="min-w-0 space-y-1 text-sm font-semibold text-[var(--text)]">
        <span>{s.search.district}</span>
        <select
          className={SELECT}
          disabled={!data}
          value={profile.districtId ?? ""}
          onChange={(e) => onChange({ ...profile, districtId: e.target.value || null })}
        >
          <option value="">{s.search.allDistricts}</option>
          {data?.districts.map((d) => (
            <option key={d.id} value={d.id}>
              {displayName(d.name, lang)}
            </option>
          ))}
        </select>
      </label>
      <label className="min-w-0 space-y-1 text-sm font-semibold text-[var(--text)]">
        <span>{s.search.crop}</span>
        <select
          className={SELECT}
          disabled={!data}
          value={profile.cropId ?? ""}
          onChange={(e) => onChange({ ...profile, cropId: e.target.value || null })}
        >
          <option value="">{s.search.allCrops}</option>
          {data?.crops.map((c) => (
            <option key={c.id} value={c.id}>
              {displayName(c.nameEn, lang)}
            </option>
          ))}
        </select>
      </label>
      </div>
    </details>
  );
}
