import os, zipfile, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ZIP = ROOT / "smartphone-manufacturing-simulation-game (2).zip"
SITE = ROOT / "site"
if SITE.exists():
    shutil.rmtree(SITE)
SITE.mkdir()
with zipfile.ZipFile(ZIP) as z:
    z.extractall(SITE)

# Static export for GitHub Pages project site.
(SITE / "next.config.ts").write_text("""import type { NextConfig } from "next";
const nextConfig: NextConfig = {
  output: "export",
  trailingSlash: true,
  images: { unoptimized: true },
  basePath: "/Gg",
  assetPrefix: "/Gg/",
};
export default nextConfig;
""", encoding="utf-8")

# The Zustand store already persists the complete game locally. Remove remote DB save/load.
game = SITE / "src/app/game/page.tsx"
s = game.read_text(encoding="utf-8")
a = s.index("  // Restaura do banco se não houver save local")
b = s.index("  // Painel de qualidade gráfica", a)
replacement = """  // GitHub Pages: o estado do jogo é salvo automaticamente no armazenamento local do navegador.
  const saveRemote = useMemo(
    () => async () => {
      if (useGame.getState().g.started) {
        setSaveMsg("Salvo neste dispositivo");
      }
    },
    [],
  );
  useEffect(() => {
    if (!g.started) return;
    saveRemote();
    const id = setInterval(saveRemote, 30000);
    return () => clearInterval(id);
  }, [g.started, saveRemote]);

"""
s = s[:a] + replacement + s[b:]
game.write_text(s, encoding="utf-8")

# Mini-game leaderboard is kept on this device instead of a server database.
assembly = SITE / "src/components/Assembly.tsx"
s = assembly.read_text(encoding="utf-8")
a = s.index("  const loadBoard = async () => {")
b = s.index("  const startLevel =", a)
s = s[:a] + """  const loadBoard = async () => {
    try {
      const rows = JSON.parse(localStorage.getItem("phone-empire-local-scores") || "[]");
      setBoard(Array.isArray(rows) ? rows : []);
    } catch {
      setBoard([]);
    }
  };
  useEffect(() => {
    loadBoard();
  }, []);

"""+s[b:]
a = s.index("  const submit = async () => {")
b = s.index("\n  const s = S.current;", a)
s = s[:a] + """  const submit = async () => {
    const s = S.current;
    if (!name.trim()) {
      setErr("Digite seu nome para salvar a pontuação.");
      return;
    }
    setSaving(true);
    setErr("");
    try {
      const rows = JSON.parse(localStorage.getItem("phone-empire-local-scores") || "[]");
      const next = [...(Array.isArray(rows) ? rows : []), {
        playerName: name.trim().slice(0, 40), score: s.score, level: s.level
      }].sort((a, b) => b.score - a.score).slice(0, 10);
      localStorage.setItem("phone-empire-local-scores", JSON.stringify(next));
      setSubmitted(true);
      await loadBoard();
    } catch {
      setErr("Não foi possível salvar a pontuação neste dispositivo.");
    } finally {
      setSaving(false);
    }
  };
""" + s[b:]
assembly.write_text(s, encoding="utf-8")

# API routes require PostgreSQL and cannot run on static GitHub Pages.
shutil.rmtree(SITE / "src/app/api", ignore_errors=True)
print("Prepared static PHONE EMPIRE in", SITE)
