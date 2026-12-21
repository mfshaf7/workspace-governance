// Parse source as text. Never load modules imported by the test under review.
const ts = require(process.argv[2]);
const files = JSON.parse(require("node:fs").readFileSync(0, "utf8"));
const issues = [];
for (const [file, source, changed] of files) {
  const root = ts.createSourceFile(file, source, ts.ScriptTarget.Latest, true);
  if (root.parseDiagnostics.length) throw new Error("Unable to parse " + file);
  const line = offset => root.getLineAndCharacterOfPosition(offset).line + 1;
  const bindings = new Map();
  for (const stmt of root.statements) {
    if (!ts.isImportDeclaration(stmt) || !stmt.importClause) continue;
    const moduleName = stmt.moduleSpecifier.text;
    const node = /^(?:node:)?assert(?:\/strict)?$/.test(moduleName);
    const playwright = moduleName === "@playwright/test";
    const {name, namedBindings} = stmt.importClause;
    if (node && name) bindings.set(name.text, "assert");
    if (node && namedBindings && ts.isNamespaceImport(namedBindings))
      bindings.set(namedBindings.name.text, "assert");
    if (namedBindings && ts.isNamedImports(namedBindings)) {
      for (const item of namedBindings.elements) {
        const original = (item.propertyName || item.name).text;
        if (node) bindings.set(item.name.text, original === "strict" ? "assert" : "assert." + original);
        if (playwright && original === "expect") bindings.set(item.name.text, "expect");
      }
    }
  }
  function check(node) {
    const first = line(node.getStart(root));
    const last = line(node.end);
    if (!changed.some(n => n >= first && n <= last)) return;
    const note = (level, message) => issues.push([level, file, first, message]);
    const key = node.expression.getText(root);
    const identifier = key.match(/^\w+/)?.[0];
    const binding = bindings.get(identifier);
    const call = binding ? binding + key.slice(identifier.length) : key;
    const [value, expected] = node.arguments;
    const floating = ts.isExpressionStatement(node.parent);
    const severity = binding ? "ERROR" : "REVIEW";
    if (floating && /^assert\.(rejects|doesNotReject)$/.test(call))
      note(severity, "await or return the asynchronous assertion");
    if (floating && /^expect\([\s\S]*\)\.(?:not\.)?to(?:BeVisible|BeHidden|BeEnabled|BeDisabled|HaveText|ContainText|HaveCount|HaveURL|HaveValue|HaveAttribute)$/.test(call))
      note(severity, "await or return the browser assertion");
    if (/^assert\.(throws|rejects)$/.test(call) &&
        (!expected || ts.isStringLiteralLike(expected) || ["Error", "undefined", "/.*/"].includes(expected.getText(root))))
      note("REVIEW", "check the intended rejection and protected state");
    if (/^assert(?:\.ok)?$/.test(call) && value?.kind === ts.SyntaxKind.TrueKeyword)
      note(severity, "constant assertion always succeeds");
    if (/^assert\.(?:equal|strictEqual|deepEqual|deepStrictEqual)$/.test(call) &&
        expected && value.getText(root) === expected.getText(root)) {
      const literal = ts.isNumericLiteral(value) || ts.isStringLiteralLike(value) ||
        [ts.SyntaxKind.TrueKeyword, ts.SyntaxKind.FalseKeyword, ts.SyntaxKind.NullKeyword].includes(value.kind);
      note(literal ? severity : "REVIEW", "both sides have the same expression");
    }
    if (/^(?:test|it|describe)\.(?:only|skip|fixme|todo)$/.test(call))
      note("REVIEW", "explain the coverage change");
  }
  function visit(node) {
    if (ts.isCallExpression(node)) check(node);
    ts.forEachChild(node, visit);
  }
  visit(root);
}
process.stdout.write(JSON.stringify(issues));
