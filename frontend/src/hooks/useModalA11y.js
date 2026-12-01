import { useEffect, useRef } from 'react';

const FOCUSABLE =
  'a[href], button:not([disabled]), textarea:not([disabled]), input:not([disabled]):not([type="hidden"]), select:not([disabled]), [tabindex]:not([tabindex="-1"])';

// Tracks how many modals currently hold the scroll lock, so nested or
// back-to-back modals do not restore body overflow too early.
let lockCount = 0;
let savedOverflow = '';

/**
 * Accessibility behaviour shared by every modal dialog:
 *  - locks body scroll while open
 *  - closes on Escape
 *  - keeps Tab focus inside the dialog
 *  - moves focus into the dialog on open and restores it on close
 *
 * @param {React.RefObject<HTMLElement>} ref  the element with role="dialog"
 * @param {boolean} isOpen
 * @param {() => void} onClose
 */
export function useModalA11y(ref, isOpen, onClose) {
  // Keep the latest onClose without re-running the effect (which would steal focus again).
  const onCloseRef = useRef(onClose);
  useEffect(() => {
    onCloseRef.current = onClose;
  }, [onClose]);

  useEffect(() => {
    if (!isOpen) return undefined;

    const previouslyFocused = document.activeElement;

    if (lockCount === 0) {
      savedOverflow = document.body.style.overflow;
      document.body.style.overflow = 'hidden';
    }
    lockCount += 1;

    const node = ref.current;
    if (node) {
      if (!node.hasAttribute('tabindex')) node.setAttribute('tabindex', '-1');
      const first = node.querySelector('[autofocus]') || node.querySelector(FOCUSABLE);
      (first || node).focus({ preventScroll: true });
    }

    const handleKeyDown = (e) => {
      const dialog = ref.current;
      if (!dialog) return;
      // Only the top-most dialog reacts when several are stacked.
      const dialogs = document.querySelectorAll('[role="dialog"][aria-modal="true"]');
      if (dialogs.length && dialogs[dialogs.length - 1] !== dialog) return;

      if (e.key === 'Escape') {
        e.stopPropagation();
        if (onCloseRef.current) onCloseRef.current();
        return;
      }

      if (e.key === 'Tab') {
        const focusable = Array.from(dialog.querySelectorAll(FOCUSABLE)).filter(
          (el) => el.offsetParent !== null || el === document.activeElement
        );
        if (focusable.length === 0) {
          e.preventDefault();
          dialog.focus();
          return;
        }
        const firstEl = focusable[0];
        const lastEl = focusable[focusable.length - 1];
        if (e.shiftKey && (document.activeElement === firstEl || document.activeElement === dialog)) {
          e.preventDefault();
          lastEl.focus();
        } else if (!e.shiftKey && document.activeElement === lastEl) {
          e.preventDefault();
          firstEl.focus();
        }
      }
    };

    document.addEventListener('keydown', handleKeyDown);

    return () => {
      document.removeEventListener('keydown', handleKeyDown);
      lockCount = Math.max(0, lockCount - 1);
      if (lockCount === 0) document.body.style.overflow = savedOverflow;
      if (previouslyFocused && typeof previouslyFocused.focus === 'function' && document.contains(previouslyFocused)) {
        previouslyFocused.focus({ preventScroll: true });
      }
    };
  }, [isOpen, ref]);
}

export default useModalA11y;
