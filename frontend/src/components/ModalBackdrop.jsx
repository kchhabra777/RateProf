import { createPortal } from 'react-dom';

// Renders the modal backdrop directly under <body>. A position:fixed element is positioned
// against its nearest ancestor with a transform/filter (for example a page using the .fade-in
// animation), not the viewport, which pushed dialogs off-screen. A portal sidesteps every
// ancestor, so dialogs always centre on the visible screen.
export function ModalBackdrop({ children, className = '', ...props }) {
  return createPortal(
    <div className={`modal-backdrop ${className}`.trim()} {...props}>
      {children}
    </div>,
    document.body
  );
}
