import createDOMPurify from "dompurify";
import katex from "katex";
import MarkdownIt from "markdown-it";
import {tex} from "@mdit/plugin-tex";

const markdown = new MarkdownIt({html: false, breaks: true, linkify: false});
const purifier = createDOMPurify(window);

markdown.renderer.rules.link_open = () => "";
markdown.renderer.rules.link_close = () => "";
markdown.renderer.rules.image = (tokens, index) => markdown.utils.escapeHtml(tokens[index].content);
markdown.use(tex, {
  render(expression, display) {
    const className = display ? "answer-math math-block" : "answer-math";
    return '<span class="' + className + '">' + markdown.utils.escapeHtml(expression) + "</span>";
  },
});

const markup = {
  ALLOWED_TAGS: [
    "p", "br", "hr", "strong", "em", "s", "blockquote", "pre", "code",
    "h1", "h2", "h3", "h4", "h5", "h6", "ul", "ol", "li",
    "table", "thead", "tbody", "tr", "th", "td", "span",
  ],
  ALLOWED_ATTR: ["class", "start"],
  ALLOW_ARIA_ATTR: false,
  ALLOW_DATA_ATTR: false,
  RETURN_DOM_FRAGMENT: true,
};

export function renderAnswer(target, answer) {
  const fragment = purifier.sanitize(markdown.render(answer), markup);
  for (const math of fragment.querySelectorAll(".answer-math")) {
    const expression = math.textContent.trim();
    katex.render(expression, math, {
      displayMode: math.classList.contains("math-block"),
      trust: false,
      throwOnError: false,
      maxSize: 20,
    });
  }
  target.replaceChildren(fragment);
}
