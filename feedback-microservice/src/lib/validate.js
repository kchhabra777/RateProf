// Small input guards for write endpoints. Bad input gets a clear 400 instead of reaching Prisma.
export const LIMITS = { reviewText: 3000, replyText: 1500, reason: 500, shortField: 200, tags: 20 };

export const isNonEmptyString = (v, max) => typeof v === "string" && v.trim().length > 0 && v.length <= max;
export const isOptionalString = (v, max) => v === undefined || v === null || (typeof v === "string" && v.length <= max);
export const toPositiveInt = (v) => {
  const n = Number(v);
  return Number.isSafeInteger(n) && n > 0 ? n : null;
};
