// Stops internal error details (Prisma query errors, stack traces, JS type errors, connection
// errors) from reaching API clients. Controllers still send their own friendly messages such as
// "21-day cooldown active"; only messages that look internal are replaced. The original is logged.
const INTERNAL_PATTERNS = [
  /prisma/i,
  /invocation/i,
  /\bP\d{4}\b/, // Prisma error codes
  /Argument `/,
  /Invalid value provided/i,
  /Unknown argument/i,
  /is not a function/i,
  /Cannot read propert/i,
  /undefined|null is not/i,
  /\bat\s+\S+\s*\(/, // stack frame
  /[\/]src[\/]\S+\.js/, // file paths
  /ECONN|ETIMEDOUT|ENOTFOUND|EAI_AGAIN/,
  /relation ".*" does not exist|column ".*"|violates|constraint/i,
  /SyntaxError|TypeError|ReferenceError|RangeError/,
  /Unexpected token/i,
  /connection|database|timed out/i
];

const looksInternal = (msg) => INTERNAL_PATTERNS.some((re) => re.test(msg));

export const safeErrorResponses = (req, res, next) => {
  const originalJson = res.json.bind(res);
  res.json = (body) => {
    if (res.statusCode >= 400 && body && typeof body.error === "string" && (looksInternal(body.error) || body.error.length > 300)) {
      console.error(`[masked error] ${req.method} ${req.originalUrl} -> ${res.statusCode}: ${body.error}`);
      const generic = res.statusCode >= 500 ? "Something went wrong. Please try again." : "Invalid request.";
      body = { ...body, error: generic };
      delete body.details;
      delete body.stack;
    }
    return originalJson(body);
  };
  next();
};
