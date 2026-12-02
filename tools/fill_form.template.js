// Fills the standard text fields on Ashby, Greenhouse and Lever forms by label text.
// Paste the whole file into javascript_tool. It returns which fields it filled and which it missed.
// Only fills empty text inputs. Dropdowns, radios, uploads and custom questions still need normal handling.
(() => {
  const V = __PROFILE_JSON__;

  const rules = [
    [/preferred\s*(first\s*)?name/i, "preferred"], [/first\s*name|given\s*name/i, "first"],
    [/last\s*name|surname|family\s*name/i, "last"], [/^(full\s*)?name\b|legal\s*name/i, "full"],
    [/e-?mail/i, "email"], [/phone|mobile/i, "phone"], [/linkedin/i, "linkedin"], [/github/i, "github"],
    [/portfolio|website|personal\s*site/i, "portfolio"], [/zip|postal/i, "zip"],
    [/current\s*location|^location|city.*state/i, "location"], [/^city/i, "city"],
    [/school|university|college/i, "school"], [/degree/i, "degree"], [/major|field\s*of\s*study/i, "major"],
    [/gpa/i, "gpa"], [/graduation/i, "grad"], [/current\s*(company|employer)/i, "company"],
  ];
  const setVal = (el, v) => {
    const proto = el.tagName === "TEXTAREA" ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
    Object.getOwnPropertyDescriptor(proto, "value").set.call(el, v);
    el.dispatchEvent(new Event("input", { bubbles: true }));
    el.dispatchEvent(new Event("change", { bubbles: true }));
    el.dispatchEvent(new Event("blur", { bubbles: true }));
  };
  const labelOf = (el) => {
    const byFor = el.id && document.querySelector(`label[for="${CSS.escape(el.id)}"]`);
    const txt = (byFor && byFor.innerText) || el.getAttribute("aria-label") || el.closest("label")?.innerText
      || el.closest("[class*=field],[class*=question],li,.application-question")?.querySelector("label,.text,[class*=label]")?.innerText
      || el.name || el.placeholder || "";
    return txt.replace(/\s+/g, " ").replace(/[*✱]/g, "").trim();
  };
  const filled = [], missed = [];
  document.querySelectorAll("input[type=text],input[type=email],input[type=tel],input[type=url],input:not([type])").forEach((el) => {
    if (el.offsetParent === null || el.value) return;
    const label = labelOf(el);
    const hit = rules.find(([re]) => re.test(label));
    if (hit && V[hit[1]]) { setVal(el, V[hit[1]]); filled.push(`${label} -> ${hit[1]}`); }
    else if (el.required || /\*/.test(label)) missed.push(label || "(no label)");
  });
  return JSON.stringify({ filled, missed_required: missed });
})();
