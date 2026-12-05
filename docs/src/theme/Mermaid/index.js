import React, {useState} from 'react';
import OriginalMermaid from '@theme-original/Mermaid';

import styles from './styles.module.css';

const MIN_ZOOM = 0.5;
const MAX_ZOOM = 3;
const ZOOM_STEP = 0.25;
const DEFAULT_ZOOM = 1;

export default function Mermaid(props) {
  const [zoom, setZoom] = useState(DEFAULT_ZOOM);

  function changeZoom(amount) {
    setZoom((currentZoom) =>
      Math.min(MAX_ZOOM, Math.max(MIN_ZOOM, currentZoom + amount)),
    );
  }

  return (
    <div>
      <div
        className={styles.controls}
        role="group"
        aria-label="Diagram zoom controls"
      >
        <button
          type="button"
          onClick={() => changeZoom(-ZOOM_STEP)}
          disabled={zoom === MIN_ZOOM}
          aria-label="Zoom out"
        >
          -
        </button>
        <output aria-live="polite">{Math.round(zoom * 100)}%</output>
        <button
          type="button"
          onClick={() => changeZoom(ZOOM_STEP)}
          disabled={zoom === MAX_ZOOM}
          aria-label="Zoom in"
        >
          +
        </button>
        <button
          type="button"
          onClick={() => setZoom(DEFAULT_ZOOM)}
          disabled={zoom === DEFAULT_ZOOM}
        >
          Reset
        </button>
      </div>
      <div
        className={styles.viewport}
        style={{'--mermaid-width': `${zoom * 100}%`}}
      >
        <OriginalMermaid {...props} />
      </div>
    </div>
  );
}
