// Custom oxlint rules for the project's TypeScript naming conventions.
// See the "TypeScript and React" section of the naming conventions.
//   - Types, interfaces and enums: PascalCase
//   - Variables and functions:     camelCase (PascalCase allowed for React components)
//   - Global constants:            CONSTANT_CASE

const PASCAL = /^[A-Z][A-Za-z0-9]*$/;
const CAMEL_OR_PASCAL = /^_?[A-Za-z][A-Za-z0-9]*$/;
const CONSTANT = /^[A-Z][A-Z0-9]*(_[A-Z0-9]+)*$/;

// A value that is fixed when the module loads: literals, and arrays/objects made only of them.
function isConstantValue(node) {
  if (!node) return false;
  switch (node.type) {
    case "Literal":
      return true;
    case "TemplateLiteral":
      return node.expressions.length === 0;
    case "UnaryExpression":
      return isConstantValue(node.argument);
    case "TSAsExpression":
    case "TSSatisfiesExpression":
      return isConstantValue(node.expression);
    case "ArrayExpression":
      return node.elements.every((el) => el && isConstantValue(el));
    case "ObjectExpression":
      return node.properties.every((p) => p.type === "Property" && !p.computed && isConstantValue(p.value));
    default:
      return false;
  }
}

const typeNames = {
  meta: { type: "suggestion", docs: { description: "Types, interfaces and enums must be PascalCase" } },
  create(context) {
    const check = (id, kind) => {
      if (id && !PASCAL.test(id.name)) {
        context.report({ node: id, message: `${kind} '${id.name}' must be PascalCase.` });
      }
    };
    return {
      TSTypeAliasDeclaration: (node) => check(node.id, "Type"),
      TSInterfaceDeclaration: (node) => check(node.id, "Interface"),
      TSEnumDeclaration: (node) => check(node.id, "Enum"),
    };
  },
};

const variableNames = {
  meta: { type: "suggestion", docs: { description: "Variables and functions must be camelCase; global constants CONSTANT_CASE" } },
  create(context) {
    const isTopLevel = (decl) => {
      const parent = decl.parent;
      return parent?.type === "Program" || (parent?.type === "ExportNamedDeclaration" && parent.parent?.type === "Program");
    };
    // An enum-like object paired with a type of the same name (`const Sort = {...} as const;
    // type Sort = ...`) is named like an enum, so PascalCase is allowed for it.
    const typeNamesInFile = new Set();
    return {
      Program(program) {
        for (const stmt of program.body) {
          const decl = stmt.type === "ExportNamedDeclaration" ? stmt.declaration : stmt;
          if (decl?.type === "TSTypeAliasDeclaration" || decl?.type === "TSInterfaceDeclaration") {
            typeNamesInFile.add(decl.id.name);
          }
        }
      },
      FunctionDeclaration(node) {
        if (node.id && !CAMEL_OR_PASCAL.test(node.id.name)) {
          context.report({ node: node.id, message: `Function '${node.id.name}' must be camelCase (or PascalCase for a component).` });
        }
      },
      VariableDeclarator(node) {
        if (node.id.type !== "Identifier") return; // destructuring keeps the source's names (e.g. API fields)
        const name = node.id.name;
        const decl = node.parent;
        if (decl.kind === "const" && isTopLevel(decl) && isConstantValue(node.init)) {
          if (!CONSTANT.test(name) && !(PASCAL.test(name) && typeNamesInFile.has(name))) {
            context.report({ node: node.id, message: `Global constant '${name}' must be CONSTANT_CASE.` });
          }
          return;
        }
        if (!CAMEL_OR_PASCAL.test(name) && !(decl.kind === "const" && isTopLevel(decl) && CONSTANT.test(name))) {
          context.report({ node: node.id, message: `Variable '${name}' must be camelCase.` });
        }
      },
    };
  },
};

export default {
  meta: { name: "naming" },
  rules: { "type-names": typeNames, "variable-names": variableNames },
};
