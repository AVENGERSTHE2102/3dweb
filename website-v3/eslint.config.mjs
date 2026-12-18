import next from "eslint-config-next/core-web-vitals"
// Full document navigation releases the WebGL context and page-specific ScrollTriggers.
export default [...next,{rules:{"@next/next/no-html-link-for-pages":"off","@next/next/no-img-element":"off"}}]