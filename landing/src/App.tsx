import { useState, type ReactNode } from "react";

const studentPhoto =
  "https://images.unsplash.com/photo-1758599667729-a6f0f8bd213b?crop=entropy&cs=tinysrgb&fit=crop&fm=jpg&q=85&w=1600";
const materialsPhoto =
  "https://images.unsplash.com/photo-1595278069441-2cf29f8005a4?crop=entropy&cs=tinysrgb&fit=crop&fm=jpg&q=85&w=1400";

type IconName =
  | "arrow"
  | "camera"
  | "check"
  | "coin"
  | "idea"
  | "leaf"
  | "location"
  | "menu"
  | "recycle"
  | "scan"
  | "search"
  | "spark"
  | "trash"
  | "users"
  | "wallet"
  | "x";

function Icon({ name, size = 22 }: { name: IconName; size?: number }) {
  const paths: Record<IconName, ReactNode> = {
    arrow: (
      <>
        <path d="M5 12h14" />
        <path d="m13 6 6 6-6 6" />
      </>
    ),
    camera: (
      <>
        <path d="M14.5 5 13 3H7L5.5 5H3a2 2 0 0 0-2 2v11a2 2 0 0 0 2 2h18a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2Z" />
        <circle cx="12" cy="12" r="4" />
      </>
    ),
    check: <path d="m5 12 4 4L19 6" />,
    coin: (
      <>
        <circle cx="12" cy="12" r="9" />
        <path d="M15 8.5c-.7-.5-1.7-.8-2.8-.8-1.7 0-3 .8-3 2s1 1.8 3 2.3 3 1.1 3 2.4-1.3 2.1-3 2.1c-1.2 0-2.4-.4-3.2-1.1M12 5.5v13" />
      </>
    ),
    idea: (
      <>
        <path d="M9 18h6M10 22h4" />
        <path d="M8.5 14.5A7 7 0 1 1 15.5 14.5c-.9.7-1.2 1.5-1.3 2.5h-4.4c-.1-1-.4-1.8-1.3-2.5Z" />
      </>
    ),
    leaf: (
      <>
        <path d="M20 4C11 4 5 8 5 15c0 3 2 5 5 5 7 0 10-7 10-16Z" />
        <path d="M5 21c2-6 7-10 13-14" />
      </>
    ),
    location: (
      <>
        <path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z" />
        <circle cx="12" cy="10" r="2.5" />
      </>
    ),
    menu: (
      <>
        <path d="M4 7h16M4 12h16M4 17h16" />
      </>
    ),
    recycle: (
      <>
        <path d="m7 19-3-5 3-5" />
        <path d="M4 14h6l3 5" />
        <path d="m17 5 3 5-3 5" />
        <path d="M20 10h-6l-3-5" />
      </>
    ),
    scan: (
      <>
        <path d="M4 8V4h4M16 4h4v4M20 16v4h-4M8 20H4v-4" />
        <path d="M7 12h10" />
      </>
    ),
    search: (
      <>
        <circle cx="10.5" cy="10.5" r="6.5" />
        <path d="m16 16 5 5" />
      </>
    ),
    spark: (
      <>
        <path d="m12 3 1.2 4.2L17 9l-3.8 1.8L12 15l-1.2-4.2L7 9l3.8-1.8Z" />
        <path d="m19 15 .7 2.3L22 18l-2.3.7L19 21l-.7-2.3L16 18l2.3-.7Z" />
      </>
    ),
    trash: (
      <>
        <path d="M4 7h16M9 7V4h6v3M6 7l1 14h10l1-14M10 11v6M14 11v6" />
      </>
    ),
    users: (
      <>
        <circle cx="9" cy="8" r="4" />
        <path d="M2 21c0-4 3-7 7-7s7 3 7 7" />
        <path d="M16 4a4 4 0 0 1 0 8M18 14c2.4.8 4 3 4 7" />
      </>
    ),
    wallet: (
      <>
        <path d="M3 6h16a2 2 0 0 1 2 2v11H5a2 2 0 0 1-2-2V6Z" />
        <path d="M3 7V5a2 2 0 0 1 2-2h12v4M16 11h5v4h-5a2 2 0 0 1 0-4Z" />
      </>
    ),
    x: (
      <>
        <path d="m6 6 12 12M18 6 6 18" />
      </>
    ),
  };

  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      {paths[name]}
    </svg>
  );
}

function Logo({ light = false }: { light?: boolean }) {
  return (
    <a
      href="#inicio"
      className={`logo ${light ? "logo-light" : ""}`}
      aria-label="ReciclaEdu, inicio"
    >
      <span className="logo-mark">
        <Icon name="recycle" size={20} />
      </span>
      <span>
        Recicla<span>Edu</span>
      </span>
    </a>
  );
}

function SectionHeading({
  eyebrow,
  title,
  copy,
  center = false,
}: {
  eyebrow: string;
  title: string;
  copy?: string;
  center?: boolean;
}) {
  return (
    <div className={`section-heading ${center ? "center" : ""}`}>
      <span className="eyebrow">{eyebrow}</span>
      <h2>{title}</h2>
      {copy && <p>{copy}</p>}
    </div>
  );
}

function Phone({
  screen = "result",
  className = "",
}: {
  screen?: "home" | "camera" | "result" | "reuse";
  className?: string;
}) {
  return (
    <div className={`phone ${className}`}>
      <div className="phone-top">
        <span />
        <b>9:41</b>
        <i />
      </div>
      <div className="phone-screen">
        <div className="app-head">
          <span className="mini-logo">
            <Icon name="recycle" size={14} />
          </span>
          <b>ReciclaEdu</b>
          <span className="avatar">AR</span>
        </div>
        {screen === "home" && (
          <div className="home-screen">
            <p>Hola, Andrea</p>
            <h4>¿Qué vamos a identificar hoy?</h4>
            <button>
              <Icon name="camera" size={20} /> Escanear residuo
            </button>
            <div className="tip-box">
              <Icon name="idea" size={18} />
              <span>
                <b>Tip del día</b>Separa tus envases limpios y secos.
              </span>
            </div>
            <small>Explora materiales</small>
            <div className="material-row">
              <i>PET</i>
              <i>AL</i>
              <i>CAR</i>
            </div>
          </div>
        )}
        {screen === "camera" && (
          <div className="camera-screen">
            <div className="camera-label">Centra el objeto dentro del marco</div>
            <div className="bottle">
              <span />
              <div />
            </div>
            <div className="scan-corners">
              <i />
              <i />
              <i />
              <i />
            </div>
            <div className="shutter">
              <span />
            </div>
            <small>Buena iluminación · Fondo simple</small>
          </div>
        )}
        {screen === "result" && (
          <div className="result-screen">
            <div className="result-image">
              <div className="bottle small">
                <span />
                <div />
              </div>
              <span className="found">
                <Icon name="check" size={12} /> Identificado
              </span>
            </div>
            <small>RESULTADO DEL ANÁLISIS</small>
            <h4>Botella de plástico PET</h4>
            <div className="tags">
              <span>Plástico</span>
              <span>Reciclable</span>
            </div>
            <div className="value-card">
              <span>
                <Icon name="coin" size={18} /> Valor referencial
              </span>
              <b>Potencial aprovechable</b>
              <small>Confirma el precio con un recolector local</small>
            </div>
            <div className="app-tip">
              <Icon name="check" size={16} /> Enjuaga, seca y aplasta el envase
            </div>
          </div>
        )}
        {screen === "reuse" && (
          <div className="reuse-screen">
            <span className="reuse-icon">
              <Icon name="idea" size={28} />
            </span>
            <small>IDEAS PARA APROVECHAR</small>
            <h4>Dale una segunda vida</h4>
            <div className="reuse-card">
              <b>Maceta de autorriego</b>
              <span>Fácil · 15 minutos</span>
            </div>
            <div className="reuse-card">
              <b>Organizador de escritorio</b>
              <span>Fácil · 20 minutos</span>
            </div>
            <button>
              Ver orientación de entrega <Icon name="arrow" size={16} />
            </button>
          </div>
        )}
      </div>
      <div className="phone-bar" />
    </div>
  );
}

const problems = [
  {
    icon: "search" as IconName,
    number: "01",
    title: "No sabemos clasificar",
    text: "Una botella, una caja o una lata parecen simples, pero todavía existen dudas sobre dónde va cada material.",
  },
  {
    icon: "trash" as IconName,
    number: "02",
    title: "Mezclamos lo aprovechable",
    text: "Materiales que podrían recuperarse terminan contaminados al mezclarse con los residuos comunes.",
  },
  {
    icon: "coin" as IconName,
    number: "03",
    title: "Desconocemos su valor",
    text: "Muchos estudiantes no reconocen que ciertos residuos pueden tener un potencial económico referencial.",
  },
  {
    icon: "location" as IconName,
    number: "04",
    title: "Falta orientación",
    text: "No siempre es fácil saber cómo reutilizar un residuo o dónde buscar opciones responsables para entregarlo.",
  },
];

const features = [
  {
    icon: "scan" as IconName,
    title: "Reconoce y clasifica",
    text: "Identifica materiales mediante una fotografía y aprende a separarlos correctamente.",
    screen: "camera" as const,
  },
  {
    icon: "idea" as IconName,
    title: "Reutiliza materiales",
    text: "Descubre ideas sencillas para transformar los residuos en objetos que vuelvan a ser útiles.",
    screen: "reuse" as const,
  },
  {
    icon: "wallet" as IconName,
    title: "Conoce su potencial",
    text: "Comprende su posible valor y explora alternativas para entregarlos o comercializarlos.",
    screen: "result" as const,
  },
];

function App() {
  const [menuOpen, setMenuOpen] = useState(false);
  const closeMenu = () => setMenuOpen(false);

  return (
    <div className="site">
      <header className="navbar">
        <div className="container nav-inner">
          <Logo />
          <nav className={menuOpen ? "open" : ""} aria-label="Navegación principal">
            <a href="#problematica" onClick={closeMenu}>
              Problemática
            </a>
            <a href="#como-funciona" onClick={closeMenu}>
              Cómo funciona
            </a>
            <a href="#funcionalidades" onClick={closeMenu}>
              Funcionalidades
            </a>
            <a href="#proyecto" onClick={closeMenu}>
              Sobre el proyecto
            </a>
            <a className="nav-cta" href="/app/" onClick={closeMenu}>
              Conocer el MVP <Icon name="arrow" size={17} />
            </a>
          </nav>
          <button
            className="menu-button"
            onClick={() => setMenuOpen(!menuOpen)}
            aria-label={menuOpen ? "Cerrar menú" : "Abrir menú"}
          >
            <Icon name={menuOpen ? "x" : "menu"} />
          </button>
        </div>
      </header>

      <main>
        <section className="hero" id="inicio">
          <div className="hero-dots" />
          <div className="container hero-grid">
            <div className="hero-copy">
              <div className="pill">
                <Icon name="users" size={16} /> Para estudiantes
              </div>
              <h1>
                Transforma tus residuos en <em>nuevas oportunidades.</em>
              </h1>
              <p>
                Descubre cuánto valor pueden tener tus residuos. Identifícalos, aprende a
                reciclarlos y encuentra nuevas formas de aprovecharlos.
              </p>
              <div className="hero-actions">
                <a className="button primary" href="/app/">
                  Conocer el MVP <Icon name="arrow" size={19} />
                </a>
                <a className="button secondary" href="#solucion">
                  Conoce la propuesta
                </a>
              </div>
              <div className="hero-note">
                <span>
                  <Icon name="location" size={17} />
                </span>
                <div>
                  <b>Nacido en Cochabamba</b>
                  <small>Una propuesta local para un cambio real.</small>
                </div>
              </div>
            </div>
            <div className="hero-visual">
              <div className="orange-shape" />
              <Phone screen="result" className="hero-phone" />
              <div className="float-card float-scan">
                <span>
                  <Icon name="scan" size={19} />
                </span>
                <div>
                  <b>Reconocimiento visual</b>
                  <small>Identifica el material</small>
                </div>
              </div>
              <div className="float-card float-value">
                <span>
                  <Icon name="coin" size={19} />
                </span>
                <div>
                  <b>Valor potencial</b>
                  <small>Referencia educativa</small>
                </div>
              </div>
              <span className="loop-text">IDENTIFICA · APRENDE · APROVECHA ·</span>
            </div>
          </div>
          <div className="hero-bottom">
            <div className="container">
              <span>Una nueva forma de ver lo que desechamos</span>
              <i />
              <span>Educación</span>
              <i />
              <span>Tecnología</span>
              <i />
              <span>Economía circular</span>
            </div>
          </div>
        </section>

        <section className="section problem-section" id="problematica">
          <div className="container">
            <SectionHeading
              eyebrow="La problemática"
              title="¿Y si lo que desechas realmente tuviera valor?"
              copy="Todos los días descartamos materiales aprovechables. El primer paso para cambiarlo es aprender a reconocerlos."
            />
            <div className="problem-grid">
              {problems.map((item) => (
                <article className="problem-card" key={item.title}>
                  <div className="card-top">
                    <span className="icon-box">
                      <Icon name={item.icon} />
                    </span>
                    <small>{item.number}</small>
                  </div>
                  <h3>{item.title}</h3>
                  <p>{item.text}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section className="section solution-section" id="solucion">
          <div className="container solution-grid">
            <div>
              <SectionHeading
                eyebrow="La propuesta"
                title="Reciclar puede ser más sencillo y rentable."
                copy="ReciclaEdu utiliza reconocimiento visual para ayudar a identificar residuos, comprender su clasificación y descubrir su potencial de reutilización y comercialización."
              />
              <div className="solution-quote">
                <Icon name="spark" />
                <p>
                  No se trata solo de separar basura. Se trata de aprender a ver{" "}
                  <b>recursos donde antes veíamos residuos.</b>
                </p>
              </div>
            </div>
            <div className="process-map">
              {[
                ["01", "Residuo", "camera"],
                ["02", "Identificación", "scan"],
                ["03", "Clasificación", "recycle"],
                ["04", "Valor potencial", "coin"],
                ["05", "Aprovechamiento", "leaf"],
              ].map(([n, label, icon], i) => (
                <div className="process-item" key={label}>
                  <small>{n}</small>
                  <span>
                    <Icon name={icon as IconName} />
                  </span>
                  <b>{label}</b>
                  {i < 4 && (
                    <i>
                      <Icon name="arrow" size={17} />
                    </i>
                  )}
                </div>
              ))}
            </div>
          </div>
        </section>

        <section className="section how-section" id="como-funciona">
          <div className="container">
            <SectionHeading
              eyebrow="La experiencia del MVP"
              title="De una foto a una oportunidad."
              copy="Cuatro pasos para transformar una duda cotidiana en una decisión más consciente."
              center
            />
            <div className="steps">
              <article className="step">
                <div className="step-visual mint">
                  <Phone screen="camera" />
                </div>
                <div className="step-copy">
                  <span>01</span>
                  <div>
                    <small>Primer paso</small>
                    <h3>Fotografía tu residuo</h3>
                    <p>
                      Usa la cámara de tu dispositivo y centra el material que quieres identificar.
                    </p>
                  </div>
                </div>
              </article>
              <article className="step reverse">
                <div className="step-visual pale">
                  <Phone screen="result" />
                </div>
                <div className="step-copy">
                  <span>02</span>
                  <div>
                    <small>Análisis visual</small>
                    <h3>Identifica y clasifica</h3>
                    <p>
                      La plataforma reconoce el tipo de material y te muestra su categoría con
                      recomendaciones para separarlo.
                    </p>
                    <div className="mini-tags">
                      <i>Plástico</i>
                      <i>Papel</i>
                      <i>Vidrio</i>
                      <i>Metal</i>
                    </div>
                  </div>
                </div>
              </article>
              <article className="step">
                <div className="step-visual peach">
                  <div className="economic-card">
                    <div>
                      <span>
                        <Icon name="coin" />
                      </span>
                      <small>VALOR REFERENCIAL</small>
                    </div>
                    <h4>Botella PET</h4>
                    <p>Material reciclable con potencial de aprovechamiento.</p>
                    <hr />
                    <ul>
                      <li>
                        <Icon name="check" size={15} /> Limpia y seca
                      </li>
                      <li>
                        <Icon name="check" size={15} /> Separa la tapa
                      </li>
                      <li>
                        <Icon name="check" size={15} /> Consulta referencias locales
                      </li>
                    </ul>
                    <small className="disclaimer">
                      El valor es orientativo, no representa un pago garantizado.
                    </small>
                  </div>
                </div>
                <div className="step-copy">
                  <span>03</span>
                  <div>
                    <small>Nueva perspectiva</small>
                    <h3>Descubre su posible valor</h3>
                    <p>
                      Conoce una referencia educativa sobre el potencial económico del material y
                      cómo prepararlo para aprovecharlo.
                    </p>
                  </div>
                </div>
              </article>
              <article className="step reverse">
                <div className="step-visual yellow">
                  <Phone screen="reuse" />
                </div>
                <div className="step-copy">
                  <span>04</span>
                  <div>
                    <small>Cierra el ciclo</small>
                    <h3>Reutiliza o comercializa</h3>
                    <p>
                      Explora ideas prácticas de reutilización y orientación para buscar lugares
                      donde entregar materiales.
                    </p>
                  </div>
                </div>
              </article>
            </div>
          </div>
        </section>

        <section className="section features-section" id="funcionalidades">
          <div className="container">
            <SectionHeading
              eyebrow="Funcionalidades principales"
              title="Todo lo necesario para empezar a mirar distinto."
              center
            />
            <div className="feature-grid">
              {features.map((feature, i) => (
                <article className="feature-card" key={feature.title}>
                  <div className="feature-number">0{i + 1}</div>
                  <span className="icon-box">
                    <Icon name={feature.icon} />
                  </span>
                  <h3>{feature.title}</h3>
                  <p>{feature.text}</p>
                  <div className={`feature-mock mock-${i}`}>
                    <Phone screen={feature.screen} />
                  </div>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section className="section value-section">
          <div className="container value-grid">
            <div className="value-photo">
              <img src={materialsPhoto} alt="Botellas y latas separadas para reciclaje" />
              <div className="photo-caption">
                <span>
                  <Icon name="recycle" />
                </span>
                <p>
                  <b>Materiales, no basura.</b>
                  <small>Clasificar es el inicio de una nueva oportunidad.</small>
                </p>
              </div>
            </div>
            <div>
              <SectionHeading
                eyebrow="El valor económico del reciclaje"
                title="La basura puede convertirse en una oportunidad."
                copy="Muchos materiales que desechamos todavía pueden aprovecharse. Clasificarlos correctamente ayuda al medioambiente y permite descubrir su potencial económico."
              />
              <div className="material-list">
                {[
                  ["PET", "Botellas plásticas", "Reciclable"],
                  ["PAP", "Papel y cartón", "Reutilizable"],
                  ["ALU", "Latas de aluminio", "Aprovechable"],
                ].map(([code, name, status]) => (
                  <div key={code}>
                    <b>{code}</b>
                    <span>{name}</span>
                    <small>{status}</small>
                  </div>
                ))}
              </div>
              <p className="reference-note">
                <Icon name="idea" size={18} /> Las referencias dependen del estado del material y
                del contexto local. ReciclaEdu no garantiza precios ni pagos.
              </p>
            </div>
          </div>
        </section>

        <section className="section audience-section" id="proyecto">
          <div className="container audience-grid">
            <div className="audience-copy">
              <SectionHeading
                eyebrow="Nuestra comunidad"
                title="El cambio comienza con los estudiantes."
                copy="ReciclaEdu está pensado para estudiantes de Cochabamba que quieren aprender a reciclar, aprovechar sus residuos y construir hábitos responsables."
              />
              <div className="audience-facts">
                <div>
                  <b>CBBA</b>
                  <span>Bolivia</span>
                </div>
                <div>
                  <b>100%</b>
                  <span>Enfoque educativo</span>
                </div>
              </div>
            </div>
            <div className="audience-photo">
              <img
                src={studentPhoto}
                alt="Jóvenes universitarios participando en una actividad ambiental"
              />
              <span className="photo-label">
                <Icon name="leaf" size={18} /> Aprender haciendo
              </span>
            </div>
          </div>
        </section>

        <section className="section motivation-section">
          <div className="container">
            <SectionHeading
              eyebrow="Queremos escucharte"
              title="¿Qué te motivaría a reciclar?"
              copy="Estas son posibilidades que el proyecto busca investigar con estudiantes; no son beneficios ni funcionalidades confirmadas."
              center
            />
            <div className="motivation-list">
              {[
                ["01", "Recibir dinero por materiales reciclables", "coin"],
                ["02", "Aprender a clasificar y reutilizar", "idea"],
                ["03", "Encontrar lugares de entrega", "location"],
                ["04", "Acumular puntos o recompensas", "spark"],
                ["05", "Reducir la contaminación ambiental", "leaf"],
              ].map(([n, label, icon]) => (
                <div key={n}>
                  <small>{n}</small>
                  <span>
                    <Icon name={icon as IconName} />
                  </span>
                  <b>{label}</b>
                  <i>Posible motivación</i>
                </div>
              ))}
            </div>
          </div>
        </section>

        <section className="cta-section">
          <div className="container cta-inner">
            <div className="cta-art">
              <span>
                <Icon name="recycle" size={68} />
              </span>
              <i />
              <b />
            </div>
            <div>
              <span className="eyebrow light">Un futuro más circular</span>
              <h2>
                Cada residuo tiene una oportunidad. <em>Aprende a descubrirla.</em>
              </h2>
              <p>
                Únete a una nueva forma de entender el reciclaje. Aprende, identifica y aprovecha el
                valor de tus residuos con ReciclaEdu.
              </p>
              <a className="button orange" href="/app/">
                Abrir ReciclaEdu <Icon name="arrow" size={19} />
              </a>
            </div>
          </div>
        </section>
      </main>

      <footer>
        <div className="container footer-grid">
          <div>
            <Logo light />
            <p>Tecnología y educación para transformar la manera en que vemos nuestros residuos.</p>
          </div>
          <div>
            <b>Explora</b>
            <a href="#problematica">Problemática</a>
            <a href="#como-funciona">Cómo funciona</a>
            <a href="#funcionalidades">Funcionalidades</a>
          </div>
          <div>
            <b>Proyecto</b>
            <a href="#proyecto">Nuestra comunidad</a>
            <span>
              <Icon name="location" size={16} /> Cochabamba, Bolivia
            </span>
          </div>
        </div>
        <div className="container footer-bottom">
          <span>© 2025 ReciclaEdu</span>
          <p>Educación ambiental para construir un futuro sostenible.</p>
        </div>
      </footer>
    </div>
  );
}

export default App;
