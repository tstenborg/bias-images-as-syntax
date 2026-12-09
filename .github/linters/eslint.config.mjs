// Configure eslint-plugin-n to recognise TypeScript.
export default [
  {
    settings: {
      n: {
        tryExtensions: [
          ".ts",
          ".tsx",
          ".d.ts",
          ".js",
          ".jsx",
          ".json",
          ".node",
        ],
        tsconfigPath: "./tsconfig.json",
      },
    },
    rules: {
      "n/no-missing-import": [
        "error",
        {
          ignoreTypeImport: true,
        },
      ],
    },
  },
];
