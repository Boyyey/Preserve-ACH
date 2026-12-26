"use client";

import { useEffect, useRef, useState } from "react";
import maplibregl from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
import { api, CommunitySite, Dialect } from "@/lib/api";
import { useLang } from "@/lib/use-lang";
import { t } from "@/lib/i18n";

const OSM_STYLE = {
  version: 8,
  sources: {
    osm: {
      type: "raster",
      tiles: ["https://tile.openstreetmap.org/{z}/{x}/{y}.png"],
      tileSize: 256,
      attribution: "© OpenStreetMap contributors",
    },
  },
  layers: [{ id: "osm", type: "raster", source: "osm" }],
};

export default function AtlasPage() {
  const lang = useLang();
  const mapContainer = useRef<HTMLDivElement>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const [sites, setSites] = useState<CommunitySite[]>([]);
  const [dialects, setDialects] = useState<Dialect[]>([]);
  const [selected, setSelected] = useState<CommunitySite | null>(null);

  useEffect(() => {
    api.communitySites().then(setSites).catch(() => {});
    api.dialects().then(setDialects).catch(() => {});
  }, []);

  useEffect(() => {
    if (!mapContainer.current || mapRef.current) return;
    const map = new maplibregl.Map({
      container: mapContainer.current,
      style: OSM_STYLE as maplibregl.StyleSpecification,
      center: [54.3, 27.4],
      zoom: 8,
    });
    map.addControl(new maplibregl.NavigationControl(), "top-right");
    mapRef.current = map;
    return () => {
      map.remove();
      mapRef.current = null;
    };
  }, []);

  useEffect(() => {
    const map = mapRef.current;
    if (!map || sites.length === 0) return;
    const onLoad = () => {
      for (const s of sites) {
        const el = document.createElement("div");
        el.className = "h-4 w-4 rounded-full border-2 border-white shadow cursor-pointer";
        el.style.backgroundColor = "#c4703f";
        el.title = s.name;
        el.addEventListener("click", () => setSelected(s));
        new maplibregl.Marker({ element: el }).setLngLat([s.longitude, s.latitude]).addTo(map);
      }
      map.fitBounds(
        sites.reduce(
          (b, s) => b.extend([s.longitude, s.latitude] as [number, number]),
          new maplibregl.LngLatBounds(
            [sites[0].longitude, sites[0].latitude],
            [sites[0].longitude, sites[0].latitude]
          )
        ),
        { padding: 60, maxZoom: 10 }
      );
    };
    if (map.isStyleLoaded()) onLoad();
    else map.once("load", onLoad);
  }, [sites]);

  const dialectName = (id: number | null) =>
    dialects.find((d) => d.id === id)?.name ?? (id ? `Dialect #${id}` : "Unspecified");

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">{t(lang, "atlas.title")}</h1>
        <p className="mt-1 max-w-2xl text-achomi-ink/60">
          {lang === "fa"
            ? "جغرافیای زبانی جوامع اچمی‌زبان. مرزهای گویشی گرادیان تنوع‌اند نه خطوط سخت — نشانگرها جوامع مستند را نشان می‌دهند نه مرز."
            : "The linguistic geography of Achomi-speaking communities. Dialect areas are gradients of variation, not rigid borders — markers show documented communities, not boundaries."}
        </p>
      </div>
      <div className="grid gap-4 lg:grid-cols-[1fr_300px]">
        <div className="relative">
          <div ref={mapContainer} className="h-[480px] w-full rounded-xl border border-achomi-clay/30" />
          {selected && (
            <div className="absolute top-3 left-3 z-10 max-w-xs rounded-xl border border-achomi-clay/30 bg-white/95 p-4 shadow">
              <div className="flex items-start justify-between gap-2">
                <h2 className="font-bold">{selected.name}</h2>
                <button onClick={() => setSelected(null)} className="text-achomi-ink/40 hover:text-achomi-ink">✕</button>
              </div>
              <p className="mt-1 text-xs text-achomi-clay font-medium">{dialectName(selected.dialect_id)}</p>
              {selected.description && <p className="mt-1 text-sm text-achomi-ink/70">{selected.description}</p>}
              {selected.notes && <p className="mt-1 text-sm text-achomi-ink/50">{selected.notes}</p>}
            </div>
          )}
        </div>
        <aside className="rounded-xl border border-achomi-clay/20 bg-white/70 p-4">
          <h2 className="font-bold mb-3">{lang === "fa" ? "جوامع" : "Communities"} ({sites.length})</h2>
          <ul className="space-y-2 text-sm">
            {sites.map((s) => (
              <li key={s.id}>
                <button onClick={() => setSelected(s)} className="w-full text-left rounded-lg px-2 py-1.5 hover:bg-achomi-clay/10">
                  <span className="font-medium">{s.name}</span>
                  <span className="block text-xs text-achomi-ink/50">{dialectName(s.dialect_id)} · {s.country}</span>
                </button>
              </li>
            ))}
          </ul>
        </aside>
      </div>
    </div>
  );
}
