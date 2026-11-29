import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from "react";
import type { ReactNode } from "react";
import {
  createTheme,
  CssBaseline,
  IconButton,
  ThemeProvider,
  Tooltip,
} from "@mui/material";
import { useTranslation } from "react-i18next";
import i18n from "./i18n";

export type Mode = "light" | "dark";

const STORAGE_KEY = "pharmacy-theme";

// Own translations, so the existing locale files do not need to change.
const labels: Record<string, { toDark: string; toLight: string }> = {
  en: { toDark: "Switch to dark theme", toLight: "Switch to light theme" },
  ru: { toDark: "Включить тёмную тему", toLight: "Включить светлую тему" },
  kk: { toDark: "Қараңғы тақырыпқа ауысу", toLight: "Жарық тақырыпқа ауысу" },
};
for (const [code, text] of Object.entries(labels)) {
  i18n.addResourceBundle(
    code,
    "translation",
    { themeToDark: text.toDark, themeToLight: text.toLight },
    true,
    false,
  );
}

export function initialMode(): Mode {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved === "light" || saved === "dark") return saved;
  } catch {
    // Storage can be blocked; fall back to the system preference.
  }
  const prefersDark =
    typeof window !== "undefined" &&
    typeof window.matchMedia === "function" &&
    window.matchMedia("(prefers-color-scheme: dark)").matches;
  return prefersDark ? "dark" : "light";
}

export function buildTheme(mode: Mode) {
  const dark = mode === "dark";
  return createTheme({
    palette: {
      mode,
      primary: { main: dark ? "#7fc4a3" : "#245746" },
      background: dark
        ? { default: "#101713", paper: "#18211c" }
        : { default: "#f5f6f2" },
      text: dark
        ? { primary: "#e4ede7", secondary: "#9bb0a4" }
        : { primary: "#182b25", secondary: "#66746b" },
      error: { main: dark ? "#f08a8c" : "#a53335" },
    },
    typography: {
      fontFamily: '"Inter Variable", Inter, Arial, sans-serif',
      fontSize: 13,
    },
    shape: { borderRadius: 10 },
    components: {
      MuiButton: {
        defaultProps: { disableElevation: true },
        styleOverrides: {
          root: {
            textTransform: "none",
            minHeight: 44,
            fontWeight: 600,
            fontSize: 12,
            borderRadius: 8,
            paddingInline: 18,
          },
        },
      },
      MuiTextField: { defaultProps: { variant: "outlined" } },
      MuiOutlinedInput: {
        styleOverrides: {
          root: { fontSize: 13, background: dark ? "#141d18" : "#fff" },
          notchedOutline: { borderColor: dark ? "#34443c" : "#d9e1d3" },
        },
      },
      MuiInputLabel: { styleOverrides: { root: { fontSize: 13 } } },
      MuiDialog: { styleOverrides: { paper: { borderRadius: 18 } } },
      MuiDialogTitle: {
        styleOverrides: {
          root: {
            padding: "27px 28px 18px",
            fontSize: 22,
            fontWeight: 600,
            letterSpacing: "-.03em",
          },
        },
      },
      MuiDialogContent: {
        styleOverrides: { root: { padding: "10px 28px 24px" } },
      },
      MuiDialogActions: {
        styleOverrides: {
          root: {
            padding: "18px 28px",
            borderTop: "1px solid " + (dark ? "#2a3731" : "#e1e7df"),
          },
        },
      },
    },
  });
}

type ColorModeValue = { mode: Mode; toggle: () => void };
const ColorModeContext = createContext<ColorModeValue>({
  mode: "light",
  toggle: () => {},
});

export function useColorMode() {
  return useContext(ColorModeContext);
}

export function ThemeToggle() {
  const { mode, toggle } = useColorMode();
  const { t } = useTranslation();
  const label = mode === "dark" ? t("themeToLight") : t("themeToDark");
  return (
    <Tooltip title={label}>
      <IconButton
        className="theme-toggle"
        onClick={toggle}
        aria-label={label}
        aria-pressed={mode === "dark"}
      >
        {mode === "dark" ? (
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
            <circle cx="12" cy="12" r="4" />
            <path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" />
          </svg>
        ) : (
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
            <path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z" />
          </svg>
        )}
      </IconButton>
    </Tooltip>
  );
}

export function ColorModeProvider({ children }: { children: ReactNode }) {
  const [mode, setMode] = useState<Mode>(initialMode);

  useEffect(() => {
    document.documentElement.dataset.theme = mode;
    try {
      localStorage.setItem(STORAGE_KEY, mode);
    } catch {
      // Not persisted when storage is unavailable; the choice still applies now.
    }
  }, [mode]);

  const toggle = useCallback(
    () => setMode((current) => (current === "dark" ? "light" : "dark")),
    [],
  );
  const value = useMemo(() => ({ mode, toggle }), [mode, toggle]);
  const theme = useMemo(() => buildTheme(mode), [mode]);

  return (
    <ColorModeContext.Provider value={value}>
      <ThemeProvider theme={theme}>
        <CssBaseline />
        {children}
        <ThemeToggle />
      </ThemeProvider>
    </ColorModeContext.Provider>
  );
}
