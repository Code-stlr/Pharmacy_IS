import { useState, type FormEvent } from "react";
import { Alert, Button, Dialog, DialogActions, DialogContent, DialogContentText, DialogTitle, Stack, TextField } from "@mui/material";
import { useTranslation } from "react-i18next";
import { api, ApiError } from "./api";

export default function DeleteAccount({ confirmation, managed, onClose, onDeleted }: {
  confirmation: string; managed: boolean; onClose: () => void; onDeleted: () => void;
}) {
  const { t } = useTranslation();
  const [value, setValue] = useState(""), [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false), [error, setError] = useState("");
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy || value.trim().toLowerCase() !== confirmation.toLowerCase()) return;
    setBusy(true); setError("");
    try {
      await api("auth/account/", "DELETE", { confirmation: value.trim(), ...(!managed ? { password } : {}) });
      onDeleted();
    } catch (reason) {
      setError(reason instanceof ApiError ? reason.code : "error");
      setBusy(false);
    }
  }
  return <Dialog open onClose={busy ? undefined : onClose} fullWidth maxWidth="sm" aria-labelledby="delete-account-title" aria-describedby="delete-account-description">
    <form onSubmit={submit} aria-busy={busy}>
      <DialogTitle id="delete-account-title">{t("deleteMyAccount")}</DialogTitle>
      <DialogContent><Stack spacing={2} sx={{ pt: 1 }}>
        <DialogContentText id="delete-account-description">{t("deleteAccountHelp")}</DialogContentText>
        {error && <Alert severity="error">{t(error, { defaultValue: t("error") })}</Alert>}
        <TextField autoFocus label={t(managed ? "email" : "username")} helperText={t("deleteAccountConfirm", { value: confirmation })} value={value} onChange={(event) => setValue(event.target.value)} required fullWidth disabled={busy} autoComplete="off" />
        {!managed && <TextField label={t("currentPassword")} type="password" value={password} onChange={(event) => setPassword(event.target.value)} required fullWidth disabled={busy} autoComplete="current-password" />}
      </Stack></DialogContent>
      <DialogActions><Button onClick={onClose} disabled={busy}>{t("cancel")}</Button><Button color="error" variant="contained" type="submit" disabled={busy || value.trim().toLowerCase() !== confirmation.toLowerCase() || (!managed && !password)}>{t(busy ? "loading" : "deleteMyAccount")}</Button></DialogActions>
    </form>
  </Dialog>;
}
