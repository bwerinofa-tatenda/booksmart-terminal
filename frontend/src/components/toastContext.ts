import { createContext, useContext } from 'react';

export type ShowToast = (message: string) => void;

export const ToastContext = createContext<ShowToast>(() => undefined);

/** Returns `show(message)` — renders a transient status toast (§3.3). */
export function useToast(): ShowToast {
  return useContext(ToastContext);
}
