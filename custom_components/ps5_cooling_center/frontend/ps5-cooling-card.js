/*
 * PS5 Cooling and System Center – dashboard card.
 *
 * Six designs and six colour schemes for one console. The integration ships and
 * loads this file itself; no separate resource has to be added.
 *
 *   type: custom:ps5-cooling-card
 *   device_id: …        # optional, otherwise the first console
 *   design: xray        # xray | studio | cockpit | cinema | compact | terminal
 *   color: midnight     # midnight | neon | copper | blueprint | light | ha
 *   hide_switcher: true # no buttons on the card to change design and colour
 *   name: Living room   # optional heading
 *
 * Plain JavaScript, no dependencies. Every text that comes from the console (game
 * titles, payload names, job names) goes through esc() before it reaches the DOM.
 */
const DOMAIN = "ps5_cooling_center";
const DESIGNS = ["xray", "studio", "cockpit", "cinema", "compact", "terminal"];
const COLORS = ["midnight", "neon", "copper", "blueprint", "light", "ha"];
// Picture behind the "studio" design and the pixel size its panel positions refer to.
// It carries the card's own ?v=<version>, so both are replaced together after an update.
const BACKDROP = `/${DOMAIN}/studio.webp${new URL(import.meta.url).search}`;
const SWATCH = {
  midnight: ["#4f9dff", "#111a2b"],
  neon: ["#ff2fd0", "#120a22"],
  copper: ["#e8935a", "#1b1613"],
  blueprint: ["#9fdcff", "#0c3468"],
  light: ["#1766d6", "#ffffff"],
  ha: ["var(--primary-color)", "var(--card-background-color)"],
};

/* ---------- texts ---------- */
const KEYS = [
  "xray", "cockpit", "cinema", "compact", "terminal", "studio", "temps",
  "midnight", "neon", "copper", "blueprint", "light", "ha",
  "playing", "paused", "ready", "standby", "off", "noapp", "hot",
  "cooling", "target", "night", "on", "no", "history", "load", "fps",
  "console", "firmware", "app", "backup", "job", "none", "payloads", "asleep",
  "fan", "stopped", "gpu", "free", "power", "controller", "today", "peak",
  "start", "rest", "restart", "shutdown", "close", "closeWarn", "cancel",
  "home", "schematic", "game", "profile", "noConsole", "noWake",
  "edDevice", "edDesign", "edColor", "edSwitcher", "edName",
];
const TEXTS = {
  en: [
    "X-ray", "Cockpit", "Cinema", "Compact", "Terminal", "Hologram", "Temperatures",
    "Midnight", "Neon", "Copper", "Blueprint", "Light", "Like Home Assistant",
    "Playing", "Paused", "Ready", "Rest mode", "Off", "App not reachable", "Hot",
    "Cooling", "Target temperature", "Night mode", "On", "Off", "CPU history, 3 h", "CPU load", "Frames per second",
    "Console", "Firmware", "App", "Saved games backup", "Job", "none", "Payloads", "Console is asleep",
    "Fan", "stopped", "Graphics unit", "Free internal", "Power", "Controller", "Played today", "Last session peak",
    "Start game", "Rest mode", "Restart", "Shut down", "Close game", "Unsaved progress will be lost.", "Cancel",
    "Home screen", "schematic drawing", "Game", "Profile", "No PS5 console found. Set up the integration first.", "Home Assistant cannot wake a console from rest mode.",
    "Console", "Design", "Colours", "Hide the design and colour buttons", "Heading (optional)",
  ],
  de: [
    "Röntgenblick", "Cockpit", "Kino", "Kompakt", "Terminal", "Hologramm", "Temperaturen",
    "Mitternacht", "Neon", "Kupfer", "Blaupause", "Hell", "Wie Home Assistant",
    "Spielt", "Pausiert", "Bereit", "Ruhemodus", "Aus", "App nicht erreichbar", "Heiß",
    "Kühlung", "Zieltemperatur", "Nachtmodus", "An", "Aus", "Verlauf CPU, 3 Std.", "CPU-Auslastung", "Bilder pro Sekunde",
    "Konsole", "Firmware", "App", "Spielstand-Sicherung", "Auftrag", "keiner", "Payloads", "Konsole schläft",
    "Lüfter", "steht", "Grafikeinheit", "Frei intern", "Leistung", "Controller", "Heute gespielt", "Spitze letzte Sitzung",
    "Spiel starten", "Ruhemodus", "Neustart", "Ausschalten", "Spiel beenden", "Nicht Gespeichertes geht verloren.", "Abbrechen",
    "Startbildschirm", "schematische Darstellung", "Spiel", "Profil", "Keine PS5-Konsole gefunden. Richte zuerst die Integration ein.", "Aus dem Ruhemodus kann Home Assistant die Konsole nicht wecken.",
    "Konsole", "Oberfläche", "Farben", "Knöpfe für Oberfläche und Farbe ausblenden", "Überschrift (optional)",
  ],
  fr: [
    "Rayons X", "Cockpit", "Cinéma", "Compact", "Terminal", "Hologramme", "Températures",
    "Minuit", "Néon", "Cuivre", "Plan technique", "Clair", "Comme Home Assistant",
    "En jeu", "En pause", "Prête", "Mode repos", "Éteinte", "Application injoignable", "Chaude",
    "Refroidissement", "Température cible", "Mode nuit", "Activé", "Désactivé", "Historique CPU, 3 h", "Charge CPU", "Images par seconde",
    "Console", "Firmware", "Application", "Sauvegarde des parties", "Tâche", "aucune", "Payloads", "La console dort",
    "Ventilateur", "arrêté", "Processeur graphique", "Libre en interne", "Puissance", "Manette", "Joué aujourd'hui", "Pic de la dernière session",
    "Lancer le jeu", "Mode repos", "Redémarrer", "Éteindre", "Fermer le jeu", "La progression non sauvegardée sera perdue.", "Annuler",
    "Écran d'accueil", "dessin schématique", "Jeu", "Profil", "Aucune console PS5 trouvée. Configurez d'abord l'intégration.", "Home Assistant ne peut pas réveiller une console en mode repos.",
    "Console", "Interface", "Couleurs", "Masquer les boutons d'interface et de couleur", "Titre (facultatif)",
  ],
  es: [
    "Rayos X", "Cabina", "Cine", "Compacto", "Terminal", "Holograma", "Temperaturas",
    "Medianoche", "Neón", "Cobre", "Plano técnico", "Claro", "Como Home Assistant",
    "Jugando", "En pausa", "Lista", "Modo reposo", "Apagada", "Aplicación inaccesible", "Caliente",
    "Refrigeración", "Temperatura objetivo", "Modo noche", "Activado", "Desactivado", "Historial de CPU, 3 h", "Carga de CPU", "Imágenes por segundo",
    "Consola", "Firmware", "Aplicación", "Copia de partidas", "Tarea", "ninguna", "Payloads", "La consola duerme",
    "Ventilador", "parado", "Unidad gráfica", "Libre interno", "Potencia", "Mando", "Jugado hoy", "Pico de la última sesión",
    "Iniciar juego", "Modo reposo", "Reiniciar", "Apagar", "Cerrar juego", "Se perderá lo que no esté guardado.", "Cancelar",
    "Pantalla de inicio", "dibujo esquemático", "Juego", "Perfil", "No se ha encontrado ninguna PS5. Configura primero la integración.", "Home Assistant no puede despertar una consola en reposo.",
    "Consola", "Interfaz", "Colores", "Ocultar los botones de interfaz y color", "Título (opcional)",
  ],
  it: [
    "Raggi X", "Cockpit", "Cinema", "Compatto", "Terminale", "Ologramma", "Temperature",
    "Mezzanotte", "Neon", "Rame", "Progetto tecnico", "Chiaro", "Come Home Assistant",
    "In gioco", "In pausa", "Pronta", "Modalità riposo", "Spenta", "App non raggiungibile", "Calda",
    "Raffreddamento", "Temperatura desiderata", "Modalità notte", "Attiva", "Disattivata", "Storico CPU, 3 h", "Carico CPU", "Fotogrammi al secondo",
    "Console", "Firmware", "App", "Backup dei salvataggi", "Attività", "nessuna", "Payload", "La console dorme",
    "Ventola", "ferma", "Unità grafica", "Libero interno", "Potenza", "Controller", "Giocato oggi", "Picco ultima sessione",
    "Avvia gioco", "Modalità riposo", "Riavvia", "Spegni", "Chiudi gioco", "I progressi non salvati andranno persi.", "Annulla",
    "Schermata home", "disegno schematico", "Gioco", "Profilo", "Nessuna console PS5 trovata. Configura prima l'integrazione.", "Home Assistant non può risvegliare una console in riposo.",
    "Console", "Interfaccia", "Colori", "Nascondi i pulsanti di interfaccia e colore", "Titolo (facoltativo)",
  ],
  ru: [
    "Рентген", "Кокпит", "Кино", "Компактный", "Терминал", "Голограмма", "Температуры",
    "Полночь", "Неон", "Медь", "Чертёж", "Светлая", "Как в Home Assistant",
    "Идёт игра", "Пауза", "Готова", "Режим покоя", "Выключена", "Приложение недоступно", "Горячо",
    "Охлаждение", "Целевая температура", "Ночной режим", "Вкл.", "Выкл.", "История CPU, 3 ч", "Загрузка CPU", "Кадров в секунду",
    "Консоль", "Прошивка", "Приложение", "Копия сохранений", "Задание", "нет", "Payload-программы", "Консоль спит",
    "Вентилятор", "стоит", "Графический блок", "Свободно внутри", "Мощность", "Контроллер", "Наиграно сегодня", "Пик прошлого сеанса",
    "Запустить игру", "Режим покоя", "Перезагрузить", "Выключить", "Закрыть игру", "Несохранённый прогресс будет потерян.", "Отмена",
    "Главный экран", "схематичный рисунок", "Игра", "Профиль", "Консоль PS5 не найдена. Сначала настройте интеграцию.", "Home Assistant не может разбудить консоль из режима покоя.",
    "Консоль", "Интерфейс", "Цвета", "Скрыть кнопки интерфейса и цвета", "Заголовок (необязательно)",
  ],
  sv: [
    "Röntgen", "Cockpit", "Bio", "Kompakt", "Terminal", "Hologram", "Temperaturer",
    "Midnatt", "Neon", "Koppar", "Ritning", "Ljus", "Som Home Assistant",
    "Spelar", "Pausad", "Redo", "Viloläge", "Av", "Appen kan inte nås", "Varm",
    "Kylning", "Måltemperatur", "Nattläge", "På", "Av", "CPU-historik, 3 h", "CPU-belastning", "Bildrutor per sekund",
    "Konsol", "Firmware", "App", "Säkerhetskopia av sparfiler", "Jobb", "inget", "Payloads", "Konsolen sover",
    "Fläkt", "står still", "Grafikenhet", "Ledigt internt", "Effekt", "Handkontroll", "Spelat i dag", "Topp förra passet",
    "Starta spel", "Viloläge", "Starta om", "Stäng av", "Avsluta spel", "Osparade framsteg går förlorade.", "Avbryt",
    "Startskärm", "schematisk teckning", "Spel", "Profil", "Ingen PS5-konsol hittades. Konfigurera integrationen först.", "Home Assistant kan inte väcka en konsol i viloläge.",
    "Konsol", "Gränssnitt", "Färger", "Dölj knapparna för gränssnitt och färg", "Rubrik (valfritt)",
  ],
};
const textsFor = (language) => {
  const list = TEXTS[String(language || "en").slice(0, 2)] || TEXTS.en;
  return Object.fromEntries(KEYS.map((key, i) => [key, list[i]]));
};

/* ---------- helpers ---------- */
const esc = (value) =>
  String(value ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

const heat = (celsius) => {
  if (celsius == null) return "var(--muted)";
  const stops = [[42, [56, 189, 248]], [58, [52, 211, 153]], [72, [251, 191, 36]], [84, [248, 113, 113]]];
  if (celsius <= stops[0][0]) return `rgb(${stops[0][1]})`;
  for (let i = 1; i < stops.length; i++) {
    if (celsius <= stops[i][0]) {
      const [a, from] = stops[i - 1];
      const [b, to] = stops[i];
      const f = (celsius - a) / (b - a);
      return `rgb(${from.map((c, k) => Math.round(c + (to[k] - c) * f))})`;
    }
  }
  return `rgb(${stops[stops.length - 1][1]})`;
};

const meaning = (node) => ["data-ask", "data-press", "data-design", "data-profile"].map((name) => node.getAttribute(name)).join();

/* Updates `from` to look like `to` without recreating unchanged nodes, so that
   running animations, an open dropdown and keyboard focus survive new values. */
const morph = (from, to) => {
  const next = Array.from(to.childNodes);
  next.forEach((node, i) => {
    const old = from.childNodes[i];
    if (!old) from.appendChild(node);
    else if (old.nodeType !== node.nodeType || old.nodeName !== node.nodeName || (node.nodeType === 1 && meaning(old) !== meaning(node))) from.replaceChild(node, old);
    else if (old.nodeType !== 1) {
      if (old.nodeValue !== node.nodeValue) old.nodeValue = node.nodeValue;
    } else {
      for (const { name } of Array.from(old.attributes)) if (!node.hasAttribute(name)) old.removeAttribute(name);
      for (const { name, value } of Array.from(node.attributes)) if (old.getAttribute(name) !== value) old.setAttribute(name, value);
      morph(old, node);
    }
  });
  while (from.childNodes.length > next.length) from.removeChild(from.lastChild);
};

/* The device ids of this integration's consoles, in a stable order. */
const consoles = (hass) => [
  ...new Set(
    Object.values(hass?.entities || {})
      .filter((e) => e.platform === DOMAIN && e.device_id)
      .sort((a, b) => a.entity_id.localeCompare(b.entity_id))
      .map((e) => e.device_id)
  ),
];

/* ---------- styles ---------- */
const STYLE = `
:host { display:block; border-radius:var(--ha-card-border-radius,12px); overflow:hidden;
  --bg:#0a0f1a; --panel:#111a2b; --panel2:#162238; --line:#22324f; --text:#e8eefb; --muted:#8a9bbd;
  --accent:#4f9dff; --accent2:#7c6cff; --on-accent:#06101f; --ok:#34d399; --warn:#fbbf24; --bad:#f87171;
  --shell1:#eef2f9; --shell2:#aeb9cd; --chassis:#0d1423; --metal:#2b3a57; }
:host([data-color="neon"]) { --bg:#07040f; --panel:#120a22; --panel2:#1a0f31; --line:#3b1f66; --text:#f4ecff; --muted:#a58fd0;
  --accent:#00f0ff; --accent2:#ff2fd0; --on-accent:#07040f; --ok:#39ff9c; --warn:#ffe14d; --bad:#ff4d6d;
  --shell1:#2a1650; --shell2:#150a2c; --chassis:#0b0618; --metal:#3d2470; }
:host([data-color="copper"]) { --bg:#100d0b; --panel:#1b1613; --panel2:#241d18; --line:#3d3128; --text:#f6ede4; --muted:#b09d8b;
  --accent:#e8935a; --accent2:#d9b26f; --on-accent:#100d0b; --ok:#9dc183; --warn:#f2c14e; --bad:#e5645a;
  --shell1:#3a312b; --shell2:#1f1a17; --chassis:#120f0d; --metal:#4a3b30; }
:host([data-color="blueprint"]) { --bg:#082a55; --panel:#0c3468; --panel2:#104079; --line:#3a72b5; --text:#eef6ff; --muted:#a8c8ee;
  --accent:#9fdcff; --accent2:#ffffff; --on-accent:#082a55; --ok:#b6f7d0; --warn:#ffe9a3; --bad:#ffb3ab;
  --shell1:#12437e; --shell2:#0c3468; --chassis:#092c58; --metal:#2a62a6; }
:host([data-color="light"]) { --bg:#eef1f7; --panel:#ffffff; --panel2:#f4f6fb; --line:#d6ddea; --text:#17213a; --muted:#64718f;
  --accent:#1766d6; --accent2:#6a4ee0; --on-accent:#ffffff; --ok:#12915f; --warn:#b7791f; --bad:#cf3b3b;
  --shell1:#ffffff; --shell2:#c9d2e3; --chassis:#27324a; --metal:#42516f; }
:host([data-color="ha"]) { --bg:var(--primary-background-color,#fafafa); --panel:var(--card-background-color,#fff);
  --panel2:var(--secondary-background-color,#eee); --line:var(--divider-color,#ddd); --text:var(--primary-text-color,#212121);
  --muted:var(--secondary-text-color,#727272); --accent:var(--primary-color,#03a9f4); --accent2:var(--accent-color,#ff9800);
  --on-accent:var(--text-primary-color,#fff); --ok:var(--success-color,#43a047); --warn:var(--warning-color,#ffa600);
  --bad:var(--error-color,#db4437); --shell1:var(--secondary-background-color,#eee); --shell2:var(--divider-color,#ccc);
  --chassis:#1d2638; --metal:#3a4763; }

* { box-sizing:border-box; margin:0; padding:0; }
.wrap { position:relative; container-type:inline-size; background:var(--bg); color:var(--text); padding:14px;
  font-size:14px; line-height:1.45; }
button, select { font:inherit; color:inherit; cursor:pointer; background:none; border:0; }
button:focus-visible, input:focus-visible, select:focus-visible { outline:2px solid var(--accent); outline-offset:2px; }
button:disabled, select:disabled { opacity:.4; cursor:default; }

.top { display:flex; flex-wrap:wrap; gap:12px; align-items:center; justify-content:space-between; margin-bottom:12px; }
.name { display:flex; flex-wrap:wrap; align-items:center; gap:10px; font-size:19px; font-weight:600; }
.pill { font-size:12px; font-weight:600; padding:3px 10px; border-radius:99px; border:1px solid var(--line); color:var(--muted); }
.pill.on { color:var(--ok); border-color:var(--ok); } .pill.sleep { color:var(--warn); border-color:var(--warn); } .pill.hot { color:var(--bad); border-color:var(--bad); }
.pickers { display:flex; flex-wrap:wrap; gap:10px; align-items:center; }
.seg { display:flex; flex-wrap:wrap; gap:2px; background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:3px; }
.seg button { padding:5px 11px; border-radius:7px; color:var(--muted); }
.seg button[aria-pressed="true"] { background:var(--accent); color:var(--on-accent); font-weight:600; }
.swatches { display:flex; gap:7px; }
.sw { width:26px; height:26px; border-radius:50%; border:2px solid var(--line); }
.sw[aria-pressed="true"] { border-color:var(--text); box-shadow:0 0 0 2px var(--accent); }

.box { background:var(--panel); border:1px solid var(--line); border-radius:16px; padding:14px 16px; }
h3 { font-size:12px; text-transform:uppercase; letter-spacing:.09em; color:var(--muted); margin-bottom:10px; font-weight:600; }
.row { display:flex; justify-content:space-between; gap:10px; padding:6px 0; border-bottom:1px solid var(--line); }
.row:last-child { border-bottom:0; } .row span { color:var(--muted); } .row b { font-weight:600; text-align:right; overflow-wrap:anywhere; }

.xray { display:grid; grid-template-columns:230px minmax(0,1fr) 230px; gap:12px; }
.col { display:flex; flex-direction:column; gap:12px; min-width:0; }
.stage { position:relative; padding:6px; overflow:hidden;
  background:radial-gradient(ellipse at 50% 40%, color-mix(in srgb,var(--accent) 12%,transparent), transparent 65%), var(--panel); }
:host([data-color="blueprint"]) .stage { background-image:linear-gradient(var(--line) 1px,transparent 1px),linear-gradient(90deg,var(--line) 1px,transparent 1px); background-size:24px 24px; }
.stage svg { width:100%; height:auto; display:block; max-height:80vh; }
.hint { position:absolute; left:12px; bottom:8px; font-size:11px; color:var(--muted); }
.chips { display:grid; grid-template-columns:1fr 1fr; gap:8px; }
.xray .chips { display:none; }
.chip { background:var(--panel2); border-radius:10px; padding:8px 10px; border-left:3px solid var(--c,var(--accent)); min-width:0; }
.chip small { color:var(--muted); display:block; } .chip b { font-size:18px; }

.fan-rotor { transform-box:fill-box; transform-origin:center; animation:spin var(--spin,2s) linear infinite; }
@keyframes spin { to { transform:rotate(360deg); } }
.flow { stroke-dasharray:6 14; animation:flow var(--flow,1.4s) linear infinite; }
@keyframes flow { to { stroke-dashoffset:-40; } }
.glow { animation:glow 2.4s ease-in-out infinite; }
@keyframes glow { 50% { opacity:.45; } }
.asleep .fan-rotor, .asleep .flow { animation:none; }
.asleep .flow { opacity:0; }
@media (prefers-reduced-motion:reduce) { .fan-rotor,.flow,.glow { animation:none; } }
.callout { cursor:pointer; }
.callout .lead { stroke:var(--muted); stroke-width:1.2; fill:none; opacity:.55; }
.callout:hover .lead { stroke:var(--accent); opacity:1; stroke-width:2; }
.callout rect.bg { fill:var(--panel2); stroke:var(--line); }
.callout:hover rect.bg { stroke:var(--accent); }
.callout .k { fill:var(--muted); font-size:15px; } .callout .v { font-size:26px; font-weight:700; }

.payload { display:flex; align-items:center; gap:9px; padding:5px 0; overflow-wrap:anywhere; }
.dot { width:8px; height:8px; border-radius:50%; background:var(--ok); box-shadow:0 0 8px var(--ok); flex:none; }
.profile { display:flex; flex-wrap:wrap; gap:4px; margin-bottom:10px; }
.profile button { flex:1 1 auto; padding:6px 8px; border-radius:8px; border:1px solid var(--line); font-size:12.5px; }
.profile button[aria-pressed="true"] { background:var(--accent); border-color:var(--accent); color:var(--on-accent); font-weight:600; }
input[type=range] { width:100%; accent-color:var(--accent); }
.spark { width:100%; height:70px; display:block; }
.range { display:flex; justify-content:space-between; font-size:11px; color:var(--muted); }

.now { display:flex; flex-wrap:wrap; align-items:center; gap:14px; margin-top:12px; }
.cover { width:64px; height:64px; border-radius:12px; flex:none; object-fit:cover; }
.now .t { flex:1 1 200px; min-width:0; } .now .t b { font-size:17px; display:block; overflow-wrap:anywhere; } .now .t span { color:var(--muted); }
.batt { display:flex; align-items:center; gap:8px; }
.bar { width:90px; height:10px; border-radius:99px; background:var(--panel2); overflow:hidden; }
.bar i { display:block; height:100%; border-radius:99px; }
.act { display:flex; flex-wrap:wrap; gap:8px; align-items:center; }
.act button, .act select { padding:8px 14px; border-radius:10px; border:1px solid var(--line); background:var(--panel2); }
.act select { max-width:220px; }
.act select option { background:var(--panel); color:var(--text); }
.act button:hover:not(:disabled) { border-color:var(--accent); }
.act button.primary { background:var(--accent); border-color:var(--accent); color:var(--on-accent); font-weight:600; }

.gauges { display:grid; grid-template-columns:repeat(3,1fr); gap:12px; }
.gauge { text-align:center; } .gauge svg { width:100%; max-width:280px; }
.tiles { display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:12px; margin-top:12px; }
.tile small { color:var(--muted); display:block; } .tile b { font-size:26px; font-weight:700; }
.two { display:grid; grid-template-columns:2fr 1fr; gap:12px; margin-top:12px; }
.two .spark { height:170px; }

.cinema { position:relative; border-radius:18px; overflow:hidden; min-height:500px; display:flex; flex-direction:column;
  justify-content:flex-end; background:#0b1440; border:1px solid var(--line); color:#fff; }
.cinema.asleep { filter:grayscale(.8) brightness(.65); }
.cinema .scene { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }
.cinema img.scene { filter:blur(26px) brightness(.7); transform:scale(1.15); }
.cinema .art { position:absolute; right:32px; top:32px; width:min(34cqw,300px); aspect-ratio:1; object-fit:cover; border-radius:18px; box-shadow:0 20px 50px #000a; }
.cinema .over { position:relative; padding:90px 28px 24px; background:linear-gradient(transparent, rgba(3,6,14,.55) 35%, rgba(3,6,14,.92)); }
.cinema h2 { font-size:clamp(28px,5cqw,52px); line-height:1.05; margin-bottom:14px; overflow-wrap:anywhere; }
.cinema .stats { display:flex; flex-wrap:wrap; gap:26px; margin-bottom:18px; }
.cinema .stats small { color:#b8c4dd; display:block; } .cinema .stats b { font-size:24px; }
.cinema .act button, .cinema .act select { color:#fff; background:rgba(255,255,255,.12); border-color:rgba(255,255,255,.25); }
.cinema .act select option { color:#111; background:#fff; }
.cinema .act button.primary { background:var(--accent); color:var(--on-accent); }

.compact { max-width:440px; margin:0 auto; display:flex; flex-direction:column; gap:10px; }
.compact .now { margin-top:0; }

.term { font:14px/1.7 Consolas,"Cascadia Mono",ui-monospace,monospace; white-space:pre; overflow-x:auto; padding:20px;
  background:#04070a; color:#9fe8b0; border-radius:14px; border:1px solid var(--line); }
.term b { color:#e9fff0; } .term em { font-style:normal; color:#5f8a6c; }

.confirm { position:absolute; inset:0; background:#000a; display:flex; align-items:center; justify-content:center; padding:20px; z-index:2; }
.confirm .box { max-width:340px; text-align:center; }
.confirm p { color:var(--muted); margin:6px 0 0; }
.confirm .act { justify-content:center; margin-top:14px; }
.empty { padding:30px; text-align:center; color:var(--muted); }

.studio { container-type:inline-size; --text:#eef6ff; --muted:#9db6d6; --panel:#0f1a2b; --panel2:rgba(255,255,255,.09);
  --line:rgba(120,190,255,.24); --ok:#34d399; --warn:#fbbf24; --bad:#f87171; color:var(--text); }
.plate { position:relative; aspect-ratio:1672/941; background-size:100% 100%; border-radius:14px; overflow:hidden; font-size:1.16cqw; line-height:1.35; }
.hero { display:none; }
.hud { position:absolute; overflow:hidden; display:flex; flex-direction:column; justify-content:center; padding:.75cqw 1.4cqw; }
.hud > * { flex:none; }
.hud h3 { font-size:.82em; margin-bottom:.5em; color:#6fd3ff; }
.p-temps { left:3.65%; top:15.7%; width:17.65%; height:36.4%; }
.p-fan { left:3.65%; top:54.8%; width:16.3%; height:17.7%; }
.p-game { left:52.2%; top:7.7%; width:45%; height:27.3%; }
.p-pad { left:52.2%; top:37.2%; width:21.85%; height:21%; }
.p-cool { left:75.3%; top:37.2%; width:21.9%; height:21%; }
.p-console { left:52.2%; top:60.8%; width:45%; height:21.1%; }
.hud .row { padding:.45em 0; font-size:1.12em; }
.big { font-size:2.5em; font-weight:700; line-height:1.1; cursor:pointer; }
.hud .meter { height:.6em; border-radius:99px; background:var(--panel2); overflow:hidden; margin:.45em 0; flex:none; }
.hud .meter i { display:block; height:100%; border-radius:99px; }
.play { display:flex; gap:1.4cqw; align-items:center; min-width:0; }
.play > div { min-width:0; flex:1; }
.play .cover { width:11cqw; height:11cqw; }
.play .title { display:block; font-size:2em; line-height:1.15; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
.play .sub { color:var(--muted); margin-bottom:.7em; }
.hud .act { gap:.5em; }
.hud .act button, .hud .act select { padding:.35em .8em; border-radius:.6em; }
.hud .act select { max-width:16em; background:#13233c; }
.hud .box { background:none; border:0; padding:0; }
.hud .box h3 { margin-bottom:.35em; }
.hud .profile { margin-bottom:.25em; }
.hud .profile button { font-size:.9em; padding:.2em .3em; }
.p-cool .row { padding:.1em 0; font-size:1em; }
.p-cool input[type=range] { height:1.1em; }
.reading { cursor:pointer; margin-bottom:.7em; }
.reading small { display:block; color:var(--muted); font-size:1em; }
.tags { display:flex; flex-wrap:wrap; gap:.35em; margin:0 0 .35em; max-height:3.25em; overflow:hidden; }
.tags span { background:var(--panel2); border-radius:99px; padding:.05em .7em; display:flex; align-items:center; gap:.4em; }
.facts { display:flex; flex-wrap:wrap; gap:.2em 1.6em; margin-bottom:.3em; color:var(--muted); }
.p-console h3 { margin-bottom:.3em; }
.facts b { color:var(--text); font-weight:600; }

@container (max-width:760px) {
  .plate { aspect-ratio:auto; background:none !important; font-size:14px; display:flex; flex-direction:column; gap:10px; overflow:visible; }
  .hero { display:block; width:100%; max-width:420px; margin:0 auto; aspect-ratio:500/780; border-radius:14px;
    background-size:334.4% auto; background-position:29.9% 45%; }
  .hud { position:static; width:auto; height:auto; padding:14px 16px; background:var(--panel); border:1px solid var(--line); border-radius:16px; }
  .play { flex-wrap:wrap; gap:12px; }
  .play .cover { width:84px; height:84px; }
  .play > div { flex:1 1 180px; }
  .play .title { white-space:normal; }
  .tags { max-height:none; }
}
@container (max-width:940px) {
  .xray { grid-template-columns:1fr 1fr; }
  .xray .stage-col { grid-column:1 / -1; order:-1; }
  .two { grid-template-columns:1fr; }
}
@container (max-width:600px) {
  .xray, .gauges { grid-template-columns:1fr; }
  .xray .chips { display:grid; }
  .cinema .art { right:50%; transform:translateX(50%); width:48cqw; top:20px; }
  .cinema { min-height:560px; }
}
`;

/* ---------- card ---------- */
class Ps5CoolingCard extends HTMLElement {
  static getConfigForm() {
    const t = textsFor(document.querySelector("home-assistant")?.hass?.language);
    const options = (list) => list.map((value) => ({ value, label: t[value] }));
    const labels = { device_id: t.edDevice, design: t.edDesign, color: t.edColor, hide_switcher: t.edSwitcher, name: t.edName };
    return {
      schema: [
        { name: "device_id", selector: { device: { integration: DOMAIN } } },
        { name: "design", selector: { select: { mode: "dropdown", options: options(DESIGNS) } } },
        { name: "color", selector: { select: { mode: "dropdown", options: options(COLORS) } } },
        { name: "hide_switcher", selector: { boolean: {} } },
        { name: "name", selector: { text: {} } },
      ],
      computeLabel: (field) => labels[field.name],
    };
  }

  static getStubConfig(hass) {
    const first = consoles(hass)[0];
    return { ...(first ? { device_id: first } : {}), design: "xray", color: "midnight" };
  }

  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this.shadowRoot.innerHTML = `<style>${STYLE}</style><div></div>`;
    this._root = this.shadowRoot.querySelector("div");
    this.shadowRoot.addEventListener("click", (event) => this._click(event));
    this.shadowRoot.addEventListener("change", (event) => this._change(event));
    // While a finger or the mouse holds the slider nothing is redrawn under it.
    this.shadowRoot.addEventListener("pointerdown", (event) => {
      if (event.target.dataset?.target === undefined) return;
      this._dragging = true;
      const release = () => {
        window.removeEventListener("pointerup", release);
        window.removeEventListener("pointercancel", release);
        this._dragging = false;
        this._update();
      };
      window.addEventListener("pointerup", release);
      window.addEventListener("pointercancel", release);
    });
    // A control that was left may have missed updates while it had the focus.
    this.shadowRoot.addEventListener("focusout", () => setTimeout(() => this._update(), 0));
    this.shadowRoot.addEventListener("input", (event) => {
      const label = this.shadowRoot.querySelector("[data-target-label]");
      if (event.target.dataset.target !== undefined && label) label.textContent = `${event.target.value} ${event.target.dataset.unit}`;
    });
    this._history = [];
    this._historyAt = 0;
  }

  setConfig(config) {
    if (config.design && !DESIGNS.includes(config.design)) throw new Error(`design: ${DESIGNS.join(" | ")}`);
    if (config.color && !COLORS.includes(config.color)) throw new Error(`color: ${COLORS.join(" | ")}`);
    this._config = { design: "xray", color: "midnight", ...config };
    this._choice = null;
    this._signature = null;
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  connectedCallback() {
    this._observer = new ResizeObserver(() => {
      const narrow = this.clientWidth > 0 && this.clientWidth < 628;
      if (narrow !== this._narrow) {
        this._narrow = narrow;
        this._signature = null;
        this._render();
      }
    });
    this._observer.observe(this);
  }

  disconnectedCallback() {
    this._observer?.disconnect();
  }

  getCardSize() {
    return 14;
  }

  getGridOptions() {
    return { columns: "full", min_columns: 6 };
  }

  /* ----- state access ----- */
  _resolve() {
    const hass = this._hass;
    if (this._registry === hass.entities && this._wanted === this._config.device_id) return;
    this._registry = hass.entities;
    this._wanted = this._config.device_id;
    this._device = this._config.device_id || consoles(hass)[0];
    this._ids = {};
    for (const e of Object.values(hass.entities || {})) {
      if (e.platform !== DOMAIN || e.device_id !== this._device) continue;
      const domain = e.entity_id.split(".")[0];
      this._ids[e.translation_key ? `${domain}.${e.translation_key}` : domain] = e.entity_id;
    }
  }

  _st(key) {
    const state = this._hass.states[this._ids[key]];
    return state && state.state !== "unavailable" && state.state !== "unknown" ? state : null;
  }

  _num(key) {
    const value = Number(this._st(key)?.state);
    return this._st(key) && Number.isFinite(value) ? value : null;
  }

  _celsius(key) {
    const value = this._num(key);
    if (value == null) return null;
    return this._st(key).attributes.unit_of_measurement === "°F" ? ((value - 32) * 5) / 9 : value;
  }

  /* Localised value with unit, ready for the DOM. */
  _fmt(key) {
    const state = this._st(key);
    if (!state) return "–";
    return esc(this._hass.formatEntityState ? this._hass.formatEntityState(state) : `${state.state} ${state.attributes.unit_of_measurement || ""}`);
  }

  _option(key, option) {
    const state = this._hass.states[this._ids[key]];
    return esc(this._hass.formatEntityState && state ? this._hass.formatEntityState(state, option) : option);
  }

  /* The media player's state; rebuilt from the sensors if that entity is disabled. */
  _consoleState() {
    const player = this._hass.states[this._ids.media_player];
    if (player) return player;
    const power = this._st("sensor.power_state")?.state;
    if (power !== "on") return { state: power === "standby" ? "standby" : "off", attributes: {} };
    if (!this._st("sensor.app_version")) return { state: "on", attributes: {} };
    const title = this._st("sensor.game_title")?.state;
    const cover = this._st("image.cover_running")?.attributes.entity_picture;
    return { state: title ? "playing" : "idle", attributes: { media_title: title, entity_picture: title ? cover : undefined } };
  }

  _view() {
    const t = this._t;
    const player = this._consoleState();
    const state = player.state;
    const asleep = state === "standby" || state === "off" || state === "unavailable";
    const noApp = state === "on";
    const cpu = this._celsius("sensor.cpu_temperature");
    const soc = this._celsius("sensor.soc_temperature");
    const hot = !asleep && (this._st("binary_sensor.warning_active")?.state === "on" || Math.max(cpu ?? 0, soc ?? 0) >= 80);
    const picture = player.attributes.entity_picture;
    const title = player.attributes.media_title;
    const headline = state === "standby" ? t.standby : asleep ? t.off : noApp ? t.noapp : title || t.home;
    const pill = state === "standby" ? [t.standby, "sleep"] : asleep ? [t.off, ""] : noApp ? [t.noapp, "sleep"]
      : hot ? [t.hot, "hot"] : [state === "playing" ? t.playing : state === "paused" ? t.paused : t.ready, "on"];
    const power = this._st("sensor.power_live") ? "sensor.power_live" : "sensor.soc_power";
    return {
      state, asleep, locked: asleep || noApp, hot, cpu, soc,
      gpu: this._celsius("sensor.gpu_temperature"),
      m2: this._celsius("sensor.m2_temperature"),
      fan: this._num("sensor.fan_duty"),
      battery: this._num("sensor.controller_battery"),
      power, headline: esc(headline), pill,
      cover: picture ? esc(this._hass.hassUrl ? this._hass.hassUrl(picture) : picture) : null,
    };
  }

  /* ----- rendering ----- */
  _current() {
    const config = this._config;
    const base = `${config.design}|${config.color}`;
    if (config.hide_switcher) return { design: config.design, color: config.color, base };
    if (!this._choice) {
      try {
        const stored = JSON.parse(localStorage.getItem(`ps5-cooling-card:${this._device}`));
        if (stored?.base === base && DESIGNS.includes(stored.design) && COLORS.includes(stored.color)) this._choice = stored;
      } catch (err) {
        // Private windows may block storage; the configured design is used then.
      }
    }
    return this._choice || { design: config.design, color: config.color, base };
  }

  _render() {
    if (!this._config || !this._hass || this._dragging) return;
    this._resolve();
    const hass = this._hass;
    const language = hass.locale?.language || hass.language;
    this._t = textsFor(language);
    this._fetchHistory();
    const current = this._current();
    const signature = JSON.stringify([
      language, current, this._confirm, this._device, this._historyAt, hass.themes?.darkMode, hass.selectedTheme,
      Object.values(this._ids).map((id) => [id, hass.states[id]?.state, hass.states[id]?.last_updated]),
    ]);
    if (signature === this._signature) return;
    this._signature = signature;

    this.dataset.color = current.color;
    const t = this._t;
    let html;
    if (!Object.keys(this._ids).length) {
      html = `<div class="wrap"><div class="empty">${esc(t.noConsole)}</div></div>`;
    } else {
      const v = this._view();
      const device = hass.devices?.[this._device];
      const name = this._config.name || device?.name_by_user || device?.name || "PS5";
      const pickers = !this._config.hide_switcher
        ? `<div class="pickers"><div class="seg" role="group">${DESIGNS.map((d) => `<button data-design="${d}" aria-pressed="${current.design === d}">${esc(t[d])}</button>`).join("")}</div>
           <div class="swatches" role="group">${COLORS.map((c) => `<button class="sw" data-color-pick="${c}" aria-pressed="${current.color === c}" aria-label="${esc(t[c])}" title="${esc(t[c])}" style="background:linear-gradient(135deg,${SWATCH[c][0]} 50%,${SWATCH[c][1]} 50%)"></button>`).join("")}</div></div>`
        : "";
      html = `<div class="wrap"><div class="top"><div class="name">${esc(name)} <span class="pill ${v.pill[1]}">${esc(v.pill[0])}</span></div>${pickers}</div>${this[`_${current.design}`](v)}${this._dialog()}</div>`;
    }

    const template = document.createElement("template");
    template.innerHTML = html;
    morph(this._root, template.content);

    // Form controls keep their own value after use; bring them in line unless in use.
    for (const control of this.shadowRoot.querySelectorAll("[data-value]")) {
      if (control !== this.shadowRoot.activeElement) control.value = control.dataset.value;
    }
  }

  _fetchHistory() {
    const entity = this._ids["sensor.cpu_temperature"];
    if (!entity || !this._hass.callWS) return;
    if (entity !== this._historyFor) {
      this._historyFor = entity;
      this._history = [];
      this._historyAt = 0;
    }
    if (Date.now() - this._historyAt < 60000) return;
    const asked = Date.now();
    this._historyAt = asked;
    this._hass
      .callWS({
        type: "history/history_during_period",
        start_time: new Date(asked - 3 * 3600 * 1000).toISOString(),
        entity_ids: [entity],
        minimal_response: true,
        no_attributes: true,
      })
      .then((result) => {
        if (entity !== this._historyFor) return; // meanwhile another console
        this._history = (result?.[entity] || [])
          .filter((p) => p.s !== "" && p.s != null)
          .map((p) => [p.lu * 1000, Number(p.s)])
          .filter(([, value]) => Number.isFinite(value));
        this._signature = null;
        this._render();
      })
      .catch(() => {
        // Without the recorder there is simply no curve.
      });
  }

  _spark(v) {
    const points = this._history;
    if (points.length < 2) return `<svg class="spark" viewBox="0 0 240 70"></svg>`;
    const end = Date.now();
    const start = points[0][0];
    const values = points.map((p) => p[1]);
    const low = Math.min(...values);
    const high = Math.max(...values);
    const x = (time) => (((time - start) / Math.max(1, end - start)) * 240).toFixed(1);
    const y = (value) => (62 - ((value - low) / Math.max(4, high - low)) * 52).toFixed(1);
    // Values hold until the next one arrives, hence steps rather than slopes.
    const line = points.map(([time, value], i) => `${i ? `${x(time)},${y(points[i - 1][1])} ` : ""}${x(time)},${y(value)}`).join(" ");
    const last = `240,${y(values[values.length - 1])}`;
    const unit = esc(this._st("sensor.cpu_temperature")?.attributes.unit_of_measurement || "°C");
    return `<svg class="spark" viewBox="0 0 240 70" preserveAspectRatio="none"><polygon points="0,70 ${line} ${last} 240,70" fill="${heat(v.cpu)}" opacity=".16"></polygon><polyline points="${line} ${last}" fill="none" stroke="${heat(v.cpu)}" stroke-width="2" vector-effect="non-scaling-stroke"></polyline></svg>
      <div class="range"><span>min ${Math.round(low)} ${unit}</span><span>max ${Math.round(high)} ${unit}</span></div>`;
  }

  _cooling(v) {
    const t = this._t;
    const profile = this._hass.states[this._ids["select.cooling_profile_choice"]];
    const target = this._hass.states[this._ids["number.target_temperature_setting"]];
    const night = this._hass.states[this._ids["switch.night_mode"]];
    const off = (state) => (v.locked || !state || state.state === "unavailable" ? "disabled" : "");
    const unit = esc(target?.attributes.unit_of_measurement || "°C");
    // A value just set stays shown until the console reports it (or after five seconds not at all).
    const asked = this._asked;
    const pending = asked && Date.now() - asked.at < 5000 && this._num("number.target_temperature_setting") !== asked.value ? asked.value : null;
    return `<div class="box"><h3>${esc(t.cooling)}</h3>
      ${profile ? `<div class="profile">${["comfort", "balanced", "cool"].filter((o) => (profile.attributes.options || []).includes(o)).map((o) => `<button data-profile="${esc(o)}" aria-pressed="${profile.state === o}" ${off(profile)}>${this._option("select.cooling_profile_choice", o)}</button>`).join("")}</div>` : ""}
      ${target ? `<div class="row" style="border:0"><span>${esc(t.target)}</span><b data-target-label>${pending != null ? `${pending} ${unit}` : this._fmt("number.target_temperature_setting")}</b></div>
        <input type="range" data-target data-unit="${unit}" min="${Number(target.attributes.min)}" max="${Number(target.attributes.max)}" step="${Number(target.attributes.step) || 1}" data-value="${pending ?? this._num("number.target_temperature_setting") ?? Number(target.attributes.min)}" aria-label="${esc(t.target)}" ${off(target)}>` : ""}
      ${night ? `<div class="row"><span>${esc(t.night)}</span><button data-night aria-pressed="${night.state === "on"}" ${off(night)}><b>${esc(night.state === "on" ? t.on : t.no)}</b></button></div>` : ""}</div>`;
  }

  _lock(v) {
    return v.locked ? `disabled title="${esc(v.asleep ? this._t.noWake : this._t.noapp)}"` : "";
  }

  /* Home Assistant silently ignores presses on unavailable buttons, so disable those. */
  _buttonLock(v, key) {
    const gone = this._hass.states[this._ids[`button.${key}`]]?.state === "unavailable";
    return this._lock(v) || (gone ? "disabled" : "");
  }

  _gameButtons(v) {
    const games = this._hass.states[this._ids["select.game_to_start"]];
    const options = games?.attributes.options || [];
    if (!games || !this._ids["button.start_game"] || !options.length) return "";
    const off = this._lock(v);
    const chosen = options.includes(games.state) ? games.state : "";
    return `<select data-game data-value="${esc(chosen)}" aria-label="${esc(this._t.game)}" ${off}><option value="" disabled>${esc(this._t.game)} …</option>${options.map((o) => `<option value="${esc(o)}">${esc(o)}</option>`).join("")}</select>
      <button class="primary" data-press="start_game" ${this._buttonLock(v, "start_game") || (chosen ? "" : "disabled")}>${esc(this._t.start)}</button>`;
  }

  _powerButtons(v) {
    const t = this._t;
    return [["close_game", t.close], ["standby", t.rest], ["restart", t.restart], ["power_off", t.shutdown]]
      .map(([key, label]) => (this._ids[`button.${key}`] ? `<button data-ask="${key}" ${this._buttonLock(v, key)}>${esc(label)}</button>` : ""))
      .join("");
  }

  _actions(v) {
    return `<div class="act">${this._gameButtons(v)}${this._powerButtons(v)}</div>`;
  }

  _dialog() {
    if (!this._confirm) return "";
    const t = this._t;
    const label = { standby: t.rest, restart: t.restart, power_off: t.shutdown, close_game: t.close }[this._confirm];
    return `<div class="confirm"><div class="box" role="alertdialog"><b>${esc(label)}?</b>${this._confirm === "close_game" ? `<p>${esc(t.closeWarn)}</p>` : ""}
      <div class="act"><button data-cancel>${esc(t.cancel)}</button><button class="primary" data-press="${this._confirm}">${esc(label)}</button></div></div></div>`;
  }

  _coverImage(v) {
    return v.cover
      ? `<img class="cover" src="${v.cover}" alt="">`
      : `<svg class="cover" viewBox="0 0 100 100" aria-hidden="true"><rect width="100" height="100" fill="var(--panel2)"></rect><rect x="22" y="36" width="56" height="30" rx="15" fill="var(--metal)"></rect><circle cx="38" cy="51" r="5" fill="var(--muted)"></circle><circle cx="62" cy="51" r="5" fill="var(--accent)"></circle></svg>`;
  }

  _battery(v) {
    if (!this._ids["sensor.controller_battery"]) return "";
    const color = v.battery == null ? "transparent" : v.battery < 20 ? "var(--bad)" : "var(--ok)";
    return `<div class="batt" title="${esc(this._t.controller)}"><span>${esc(this._t.controller)}</span><span class="bar"><i style="width:${Math.max(0, Math.min(100, v.battery ?? 0))}%;background:${color}"></i></span><b>${this._fmt("sensor.controller_battery")}</b></div>`;
  }

  _nowBar(v) {
    const t = this._t;
    const parts = [];
    if (this._st("sensor.playtime_today")) parts.push(`${esc(t.today)}: ${this._fmt("sensor.playtime_today")}`);
    if (this._st("sensor.last_session_temperature")) parts.push(`${esc(t.peak)}: ${this._fmt("sensor.last_session_temperature")}`);
    return `<div class="box now">${this._coverImage(v)}<div class="t"><b>${v.headline}</b><span>${parts.join(" · ")}</span></div>${this._battery(v)}${this._actions(v)}</div>`;
  }

  /* [label, formatted value, colour] of the readings that exist on this console. */
  _readings(v) {
    const t = this._t;
    const list = [
      [t.fan, this._fmt("sensor.fan_duty"), "var(--accent)"],
      ["CPU", this._fmt("sensor.cpu_temperature"), heat(v.cpu)],
      ["SoC", this._fmt("sensor.soc_temperature"), heat(v.soc)],
    ];
    if (v.gpu != null) list.push([t.gpu, this._fmt("sensor.gpu_temperature"), heat(v.gpu)]);
    if (v.m2 != null) list.push(["M.2", this._fmt("sensor.m2_temperature"), heat(v.m2)]);
    if (this._num(v.power) != null) list.push([t.power, this._fmt(v.power), "var(--warn)"]);
    return list;
  }

  _chips(list) {
    return `<div class="chips">${list.map(([k, value, color]) => `<div class="chip" style="--c:${color}"><small>${esc(k)}</small><b>${value}</b></div>`).join("")}</div>`;
  }

  /* ----- design: x-ray ----- */
  _drawing(v) {
    const t = this._t;
    const narrow = this._narrow;
    const spin = v.fan ? Math.max(0.55, 48 / Math.max(5, Math.round(v.fan / 5) * 5)).toFixed(2) : 0;
    const blades = Array.from({ length: 13 }, (_, i) => `<path d="M0 -16 C 24 -30 36 -52 22 -68 C 8 -62 -6 -40 -9 -14 Z" transform="rotate(${(i * 360) / 13})" fill="var(--metal)" stroke="var(--muted)" stroke-opacity=".5"></path>`).join("");
    const fins = Array.from({ length: 21 }, (_, i) => `<line x1="${368 + i * 8.2}" y1="262" x2="${368 + i * 8.2}" y2="296" stroke="var(--muted)" stroke-opacity=".45" stroke-width="2.4"></line>`).join("");
    const pipes = [
      "M412 332 C 372 332 366 300 368 262 C 369 238 376 222 390 214",
      "M488 332 C 528 332 534 300 532 262 C 531 238 524 222 510 214",
      "M430 308 C 430 280 414 276 396 276",
      "M470 308 C 470 280 486 276 504 276",
    ];
    const die = (x, celsius, label) => `<rect x="${x}" y="324" width="48" height="52" rx="5" fill="${heat(celsius)}" fill-opacity="${celsius == null ? 0.12 : 0.32}" stroke="${heat(celsius)}" stroke-width="1.6"></rect>
      <rect class="glow" x="${x - 5}" y="319" width="58" height="62" rx="9" fill="none" stroke="${heat(celsius)}" stroke-opacity="${celsius == null ? 0 : 0.5}" stroke-width="3"></rect>
      <text x="${x + 24}" y="354" text-anchor="middle" font-size="11" font-weight="700" fill="#fff">${label}</text>`;
    const callout = (side, y, ax, ay, label, value, color, key) => {
      const x = side === "l" ? 24 : 696;
      const edge = side === "l" ? x + 180 : x;
      const knee = side === "l" ? edge + 34 : edge - 34;
      return `<g class="callout" data-more="${key}"><path class="lead" d="M${edge} ${y} H${knee} L${ax} ${ay}"></path>
        <circle cx="${ax}" cy="${ay}" r="4.5" fill="${color}" stroke="#fff" stroke-width="1.2"></circle>
        <rect class="bg" x="${x}" y="${y - 30}" width="180" height="60" rx="11"></rect>
        <rect x="${side === "l" ? x : x + 176}" y="${y - 30}" width="4" height="60" rx="2" fill="${color}"></rect>
        <text class="k" x="${x + 16}" y="${y - 9}">${esc(label)}</text><text class="v" x="${x + 16}" y="${y + 20}" fill="${color}">${value}</text></g>`;
    };
    let callouts = "";
    if (!narrow) {
      callouts =
        callout("l", 110, 408, 150, t.fan, v.asleep ? esc(t.stopped) : this._fmt("sensor.fan_duty"), v.asleep ? "var(--muted)" : "var(--accent)", "sensor.fan_duty") +
        callout("l", 236, 368, 262, "SoC", this._fmt("sensor.soc_temperature"), heat(v.soc), "sensor.soc_temperature") +
        callout("l", 362, 402, 368, "CPU", this._fmt("sensor.cpu_temperature"), heat(v.cpu), "sensor.cpu_temperature") +
        (v.m2 != null ? callout("l", 474, 382, 420, "M.2", this._fmt("sensor.m2_temperature"), heat(v.m2), "sensor.m2_temperature") : "") +
        (v.gpu != null ? callout("r", 236, 498, 330, t.gpu, this._fmt("sensor.gpu_temperature"), heat(v.gpu), "sensor.gpu_temperature") : "") +
        (this._num("sensor.free_space_internal") != null ? callout("r", 362, 528, 412, t.free, this._fmt("sensor.free_space_internal"), "var(--accent2)", "sensor.free_space_internal") : "") +
        (this._num(v.power) != null ? callout("r", 474, 505, 500, t.power, this._fmt(v.power), "var(--warn)", v.power) : "");
    }
    const air = ["M352 120 C 318 130 300 170 262 168", "M548 120 C 582 130 600 170 638 168", "M392 66 C 388 40 366 34 340 24", "M508 66 C 512 40 534 34 560 24"];
    return `<svg class="${v.asleep || !v.fan ? "asleep" : ""}" viewBox="${narrow ? "280 20 340 610" : "0 20 900 610"}" role="img" aria-label="${esc(t.schematic)}">
      <defs>
        <linearGradient id="shell" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="var(--shell1)"></stop><stop offset="1" stop-color="var(--shell2)"></stop></linearGradient>
        <linearGradient id="copper" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f2b183"></stop><stop offset="1" stop-color="#a65a32"></stop></linearGradient>
      </defs>
      <ellipse cx="450" cy="606" rx="150" ry="16" fill="#000" opacity=".35"></ellipse>
      <path d="M404 570 H496 L520 600 Q450 616 380 600 Z" fill="var(--metal)"></path>
      <path d="M356 40 C 318 60 330 200 330 320 C 330 450 316 540 340 584 L 370 574 L 370 62 Z" fill="url(#shell)" stroke="var(--line)" stroke-width="1.5"></path>
      <path d="M544 40 C 582 60 570 200 570 320 C 570 450 584 540 560 584 L 530 574 L 530 62 Z" fill="url(#shell)" stroke="var(--line)" stroke-width="1.5"></path>
      <rect x="352" y="66" width="196" height="508" rx="16" fill="var(--chassis)" stroke="var(--accent)" stroke-opacity=".35" stroke-width="1.5"></rect>
      <rect x="360" y="58" width="180" height="5" rx="2.5" class="${v.asleep ? "glow" : ""}" fill="${v.asleep ? "var(--warn)" : v.hot ? "var(--bad)" : "var(--accent)"}"></rect>
      <g transform="translate(450 160)">
        <circle r="80" fill="#05080f" stroke="var(--metal)" stroke-width="8"></circle>
        <g class="fan-rotor" style="--spin:${spin}s">${blades}<circle r="70" fill="none"></circle></g>
        <circle r="19" fill="var(--metal)" stroke="var(--accent)" stroke-width="2"></circle>
        <circle r="6" fill="var(--accent)"></circle>
      </g>
      ${fins}
      ${pipes.map((p) => `<path d="${p}" fill="none" stroke="url(#copper)" stroke-width="9" stroke-linecap="round"></path><path class="flow" d="${p}" fill="none" stroke="${heat(v.soc)}" stroke-width="3" stroke-linecap="round" style="--flow:${v.soc > 75 ? ".7s" : "1.5s"}"></path>`).join("")}
      <rect x="388" y="308" width="124" height="82" rx="9" fill="var(--metal)" stroke="var(--muted)" stroke-opacity=".6"></rect>
      ${die(398, v.cpu, "CPU")}${die(454, v.gpu ?? v.soc, "GPU")}
      ${[366, 516].map((x) => [314, 340, 366].map((y) => `<rect x="${x}" y="${y}" width="18" height="20" rx="3" fill="#10192b" stroke="var(--metal)"></rect>`).join("")).join("")}
      <rect x="366" y="406" width="108" height="30" rx="4" fill="#14453a" stroke="${heat(v.m2)}" stroke-width="1.6"></rect>
      ${[374, 404, 434].map((x) => `<rect x="${x}" y="412" width="24" height="18" rx="2" fill="#07130f"></rect>`).join("")}
      <rect x="482" y="406" width="52" height="30" rx="4" fill="var(--metal)"></rect><text x="508" y="425" text-anchor="middle" font-size="11" fill="#fff">SSD</text>
      <rect x="366" y="462" width="168" height="82" rx="10" fill="#1b2336" stroke="var(--metal)"></rect>
      ${[392, 424].map((x) => `<circle cx="${x}" cy="503" r="13" fill="none" stroke="#c9803f" stroke-width="6" stroke-dasharray="3 2"></circle>`).join("")}
      ${[456, 478, 500].map((x) => `<rect x="${x}" y="486" width="15" height="34" rx="7" fill="var(--metal)" stroke="var(--muted)" stroke-opacity=".5"></rect>`).join("")}
      ${air.map((p) => `<path class="flow" d="${p}" fill="none" stroke="var(--accent)" stroke-width="2.5" stroke-linecap="round" opacity=".7" style="--flow:${v.fan > 60 ? ".5s" : "1.3s"}"></path>`).join("")}
      <path d="M396 574 C 396 600 350 612 292 610" fill="none" stroke="var(--metal)" stroke-width="7" stroke-linecap="round"></path>
      ${callouts}
    </svg>`;
  }

  _xray(v) {
    const t = this._t;
    const row = (label, value) => `<div class="row"><span>${esc(label)}</span><b>${value}</b></div>`;
    const payloadState = this._st("sensor.running_payloads");
    const names = payloadState?.attributes.payloads || [];
    const payloads = v.asleep
      ? `<span style="color:var(--muted)">${esc(t.asleep)}</span>`
      : names.map((n) => `<div class="payload"><i class="dot"></i>${esc(n)}</div>`).join("") || "–";
    const job = this._st("binary_sensor.job_running");
    const jobText = !job ? "–" : job.state === "on" ? esc(job.attributes.what || t.on) : esc(t.none);
    return `<div class="xray">
      <div class="col">${this._cooling(v)}<div class="box"><h3>${esc(t.history)}</h3>${this._spark(v)}${row(t.load, this._fmt("sensor.cpu_load"))}${row(t.fps, this._fmt("sensor.frame_rate"))}</div></div>
      <div class="col stage-col"><div class="box stage">${this._drawing(v)}<span class="hint">${esc(t.schematic)}</span></div>${this._chips(this._readings(v))}</div>
      <div class="col"><div class="box"><h3>${esc(t.payloads)}${payloadState ? ` · ${names.length}` : ""}</h3>${payloads}</div>
        <div class="box"><h3>${esc(t.console)}</h3>${row(t.firmware, this._fmt("sensor.firmware"))}${row(t.app, this._fmt("sensor.app_version"))}${row(t.backup, this._fmt("sensor.last_save_backup"))}${row(t.job, jobText)}</div></div>
    </div>${this._nowBar(v)}`;
  }

  /* ----- design: studio (picture with six panels) ----- */
  _studio(v) {
    const t = this._t;
    const image = esc(this._hass.hassUrl ? this._hass.hassUrl(BACKDROP) : BACKDROP);
    const picture = `background-image:url('${image}')`;
    const panel = (place, heading, body) => `<div class="hud ${place}">${heading ? `<h3>${esc(heading)}</h3>` : ""}${body}</div>`;
    const meter = (value, color) => `<div class="meter"><i style="width:${Math.max(0, Math.min(100, value ?? 0))}%;background:${color}"></i></div>`;
    const row = (label, key, color) => `<div class="row" data-more="${key}"><span>${esc(label)}</span><b style="color:${color}">${this._fmt(key)}</b></div>`;
    // CPU and SoC large, whatever else this console reports as short rows below.
    const temps = [["CPU", "sensor.cpu_temperature", v.cpu], ["SoC", "sensor.soc_temperature", v.soc]]
      .map(([label, key, value]) => `<div class="reading" data-more="${key}"><small>${label}</small><div class="big" style="color:${heat(value)}">${this._fmt(key)}</div></div>`)
      .join("") +
      [[t.gpu, "sensor.gpu_temperature", v.gpu], ["M.2", "sensor.m2_temperature", v.m2]]
        .filter(([, , value]) => value != null)
        .map(([label, key, value]) => row(label, key, heat(value)))
        .join("");
    const fan = `<div class="big" data-more="sensor.fan_duty">${v.asleep ? esc(t.stopped) : this._fmt("sensor.fan_duty")}</div>${meter(v.fan, "var(--accent)")}
      ${this._num(v.power) != null ? `<div data-more="${v.power}">${esc(t.power)} <b>${this._fmt(v.power)}</b></div>` : ""}`;
    const sub = [];
    if (this._st("sensor.playtime_today")) sub.push(`${esc(t.today)}: ${this._fmt("sensor.playtime_today")}`);
    if (this._st("sensor.last_session_temperature")) sub.push(`${esc(t.peak)}: ${this._fmt("sensor.last_session_temperature")}`);
    const game = `<div class="play">${this._coverImage(v)}<div><b class="title">${v.headline}</b><div class="sub">${sub.join(" · ")}</div><div class="act">${this._gameButtons(v)}</div></div></div>`;
    const color = v.battery == null ? "transparent" : v.battery < 20 ? "var(--bad)" : "var(--ok)";
    const pad = `<div class="big" data-more="sensor.controller_battery">${this._fmt("sensor.controller_battery")}</div>${meter(v.battery, color)}`;
    const names = v.asleep ? [] : this._st("sensor.running_payloads")?.attributes.payloads || [];
    const facts = [[t.free, "sensor.free_space_internal"], [t.firmware, "sensor.firmware"], [t.app, "sensor.app_version"]]
      .filter(([, key]) => this._st(key))
      .map(([label, key]) => `<span>${esc(label)} <b>${this._fmt(key)}</b></span>`)
      .join("");
    const console_ = `${facts ? `<div class="facts">${facts}</div>` : ""}
      ${names.length ? `<div class="tags">${names.map((n) => `<span><i class="dot"></i>${esc(n)}</span>`).join("")}</div>` : ""}
      <div class="act">${this._powerButtons(v)}</div>`;
    return `<div class="studio"><div class="plate" style="${picture}"><div class="hero" style="${picture}"></div>
      ${panel("p-temps", t.temps, temps)}${panel("p-fan", t.fan, fan)}${panel("p-game", t.game, game)}
      ${panel("p-pad", t.controller, pad)}${panel("p-cool", "", this._cooling(v))}${panel("p-console", t.console, console_)}
    </div></div>`;
  }

  /* ----- design: cockpit ----- */
  _gauge(label, key, fraction, color) {
    const length = 2 * Math.PI * 80 * 0.75;
    const state = this._st(key);
    const value = this._num(key);
    const ticks = Array.from({ length: 31 }, (_, i) => `<line x1="0" y1="-96" x2="0" y2="${i % 5 ? -91 : -87}" stroke="var(--muted)" stroke-opacity=".6" transform="rotate(${-135 + i * 9})"></line>`).join("");
    const filled = Math.max(0, Math.min(1, fraction ?? 0)) * length;
    return `<div class="box gauge" data-more="${key}"><svg viewBox="-110 -108 220 190">${ticks}
      <circle r="80" fill="none" stroke="var(--panel2)" stroke-width="13" stroke-dasharray="${length} 999" transform="rotate(135)" stroke-linecap="round"></circle>
      <circle r="80" fill="none" stroke="${color}" stroke-width="13" stroke-dasharray="${filled} 999" transform="rotate(135)" stroke-linecap="round" opacity="${filled ? 1 : 0}"></circle>
      <text y="6" text-anchor="middle" font-size="44" font-weight="700" fill="var(--text)">${value == null ? "–" : Math.round(value)}</text>
      <text y="32" text-anchor="middle" font-size="14" fill="var(--muted)">${esc(state?.attributes.unit_of_measurement || "")}</text>
      <text y="72" text-anchor="middle" font-size="15" font-weight="600" fill="${color}">${esc(label)}</text></svg></div>`;
  }

  _cockpit(v) {
    const t = this._t;
    const tiles = [[t.gpu, "sensor.gpu_temperature"], [t.power, v.power], ["M.2", "sensor.m2_temperature"], [t.fps, "sensor.frame_rate"], [t.load, "sensor.cpu_load"]]
      .filter(([, key]) => this._st(key))
      .map(([label, key]) => `<div class="box tile" data-more="${key}"><small>${esc(label)}</small><b>${this._fmt(key)}</b></div>`);
    return `<div class="gauges">${this._gauge("CPU", "sensor.cpu_temperature", (v.cpu ?? 0) / 100, heat(v.cpu))}${this._gauge("SoC", "sensor.soc_temperature", (v.soc ?? 0) / 100, heat(v.soc))}${this._gauge(t.fan, "sensor.fan_duty", (v.fan ?? 0) / 100, "var(--accent)")}</div>
      <div class="tiles">${tiles.join("")}</div>
      <div class="two"><div class="box"><h3>${esc(t.history)}</h3>${this._spark(v)}</div>${this._cooling(v)}</div>${this._nowBar(v)}`;
  }

  /* ----- design: cinema ----- */
  _scene() {
    const stars = Array.from({ length: 70 }, (_, i) => `<circle cx="${(i * 197 + (i % 9) * 41) % 1200}" cy="${(i * 83 + (i % 4) * 57) % 250}" r="${i % 7 ? 1.1 : 2}" fill="#fff" opacity="${0.25 + (i % 5) * 0.12}"></circle>`).join("");
    return `<svg class="scene" viewBox="0 0 1200 560" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
      <defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1440"></stop><stop offset=".55" stop-color="#3b2a78"></stop><stop offset=".8" stop-color="#c0567a"></stop><stop offset="1" stop-color="#f0a05a"></stop></linearGradient>
      <radialGradient id="sun"><stop offset="0" stop-color="#ffe9a8"></stop><stop offset=".45" stop-color="#ffc35c"></stop><stop offset="1" stop-color="#ffc35c" stop-opacity="0"></stop></radialGradient></defs>
      <rect width="1200" height="560" fill="url(#sky)"></rect>${stars}<circle cx="870" cy="230" r="150" fill="url(#sun)"></circle><circle cx="870" cy="230" r="58" fill="#ffd77d"></circle>
      <path d="M0 400 L150 270 L260 350 L420 200 L560 340 L700 280 L860 380 L1010 250 L1200 370 V560 H0 Z" fill="#33265f"></path>
      <path d="M0 450 L120 370 L300 430 L500 320 L690 440 L900 350 L1060 430 L1200 380 V560 H0 Z" fill="#1c1a45"></path>
      <path d="M0 500 L220 420 L420 480 L640 410 L880 485 L1090 435 L1200 475 V560 H0 Z" fill="#0b0f2a"></path></svg>`;
  }

  _cinema(v) {
    const t = this._t;
    const stats = [["CPU", "sensor.cpu_temperature"], ["SoC", "sensor.soc_temperature"], [t.fan, "sensor.fan_duty"], [t.power, v.power], [t.today, "sensor.playtime_today"], [t.controller, "sensor.controller_battery"]]
      .filter(([, key]) => this._ids[key])
      .map(([label, key]) => `<div data-more="${key}"><small>${esc(label)}</small><b>${this._fmt(key)}</b></div>`);
    const art = v.cover ? `<img class="scene" src="${v.cover}" alt=""><img class="art" src="${v.cover}" alt="">` : this._scene();
    return `<section class="cinema ${v.asleep ? "asleep" : ""}">${art}<div class="over"><h2>${v.headline}</h2><div class="stats">${stats.join("")}</div>${this._actions(v)}</div></section>`;
  }

  /* ----- design: compact ----- */
  _compact(v) {
    return `<div class="compact"><div class="box now">${this._coverImage(v)}<div class="t"><b>${v.headline}</b><span>CPU ${this._fmt("sensor.cpu_temperature")} · ${esc(this._t.fan)} ${this._fmt("sensor.fan_duty")}</span></div></div>
      ${this._chips(this._readings(v))}${this._battery(v)}${this._cooling(v)}<div class="box">${this._actions(v)}</div></div>`;
  }

  /* ----- design: terminal ----- */
  _terminal(v) {
    const t = this._t;
    const rows = [["CPU", "sensor.cpu_temperature", v.cpu], ["SoC", "sensor.soc_temperature", v.soc], ["GPU", "sensor.gpu_temperature", v.gpu], ["M.2", "sensor.m2_temperature", v.m2], [t.fan, "sensor.fan_duty", v.fan], [t.controller, "sensor.controller_battery", v.battery]]
      .filter(([, key]) => this._ids[key]);
    const width = Math.max(...rows.map(([label]) => label.length), t.payloads.length) + 1;
    const bar = (value) => {
      const cells = this._narrow ? 14 : 30;
      const full = Math.max(0, Math.min(cells, Math.round(((value ?? 0) / 100) * cells)));
      return "█".repeat(full) + "░".repeat(cells - full);
    };
    const line = (label, key, value) => `${esc(label.padEnd(width))}${bar(value)}  <b>${this._fmt(key)}</b>`;
    const pad = (label) => esc(label.padEnd(width));
    const names = this._st("sensor.running_payloads")?.attributes.payloads || [];
    const profile = this._st("select.cooling_profile_choice");
    return `<div class="term"><em>ps5:~$</em> status\n\n${rows.map((r) => line(...r)).join("\n")}\n\n${pad(t.game)}<b>${v.headline}</b>\n${pad(t.profile)}<b>${profile ? this._option("select.cooling_profile_choice", profile.state) : "–"}</b>  ${esc(t.target)} <b>${this._fmt("number.target_temperature_setting")}</b>\n${pad(t.payloads)}${names.map(esc).join(", ") || "–"}\n\n<em>ps5:~$</em> <span class="glow">▌</span></div>`;
  }

  /* ----- interaction ----- */
  _press(key) {
    const entity = this._ids[`button.${key}`];
    // Home Assistant itself shows why a call failed.
    if (entity) this._hass.callService("button", "press", { entity_id: entity });
  }

  _update() {
    this._signature = null;
    this._render();
  }

  _click(event) {
    const element = event.target.closest("button, [data-more]");
    if (!element || element.disabled) return;
    const data = element.dataset;
    if (data.design || data.colorPick) {
      const current = this._current();
      this._choice = { design: data.design || current.design, color: data.colorPick || current.color, base: current.base };
      try {
        localStorage.setItem(`ps5-cooling-card:${this._device}`, JSON.stringify(this._choice));
      } catch (err) {
        // Without storage the choice lasts until the page is reloaded.
      }
      this._update();
    } else if (data.profile) {
      this._hass.callService("select", "select_option", { entity_id: this._ids["select.cooling_profile_choice"], option: data.profile });
    } else if ("night" in data) {
      this._hass.callService("switch", "toggle", { entity_id: this._ids["switch.night_mode"] });
    } else if (data.ask) {
      this._confirm = data.ask;
      this._update();
    } else if ("cancel" in data) {
      this._confirm = null;
      this._update();
    } else if (data.press) {
      this._confirm = null;
      this._press(data.press);
      this._update();
    } else if (data.more && this._ids[data.more]) {
      this.dispatchEvent(new CustomEvent("hass-more-info", { bubbles: true, composed: true, detail: { entityId: this._ids[data.more] } }));
    }
  }

  _change(event) {
    const control = event.target;
    if ("target" in control.dataset) {
      const value = Number(control.value);
      const entity = this._ids["number.target_temperature_setting"];
      this._asked = { value, at: Date.now() };
      // Arrow keys report every step; only the one the user stops on is sent.
      clearTimeout(this._send);
      this._send = setTimeout(() => this._hass.callService("number", "set_value", { entity_id: entity, value }), 500);
    } else if ("game" in control.dataset && control.value) {
      this._hass.callService("select", "select_option", { entity_id: this._ids["select.game_to_start"], option: control.value });
    }
  }
}

if (!customElements.get("ps5-cooling-card")) {
  customElements.define("ps5-cooling-card", Ps5CoolingCard);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: "ps5-cooling-card",
    name: "PS5 Cooling and System Center",
    description: "X-ray, hologram, cockpit, cinema, compact or terminal view of your console.",
    preview: true,
  });
}
