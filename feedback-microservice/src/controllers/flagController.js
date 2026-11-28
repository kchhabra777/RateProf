import { LIMITS, isOptionalString, toPositiveInt } from "../lib/validate.js";
import {
  createFlag as createFlagService,
  getAllFlags as getAllFlagsService
} from "../services/flagService.js";

export const flagReview = async (req, res) => {
  try {
    const { id } = req.params;
    const { reason } = req.body;
    const reviewId = toPositiveInt(id);
    if (!reviewId) return res.status(400).json({ error: "Invalid review id." });
    if (!isOptionalString(reason, LIMITS.reason)) {
      return res.status(400).json({ error: `Reason must be text of at most ${LIMITS.reason} characters.` });
    }

    // Reporter is the gateway-verified user (requireUser already rejected banned accounts)
    const reporterId = req.authUser.id;

    const flag = await createFlagService({
      reviewId,
      reporterId,
      reason: reason || "Inappropriate content"
    });

    return res.status(201).json({
      success: true,
      message: "Review reported successfully.",
      flag
    });
  } catch (error) {
    console.error("Flag review error:", error.message);
    return res.status(400).json({ error: error.message || "Failed to report review" });
  }
};

export const listFlags = async (req, res) => {
  try {
    const flags = await getAllFlagsService();
    return res.status(200).json({ flags });
  } catch (error) {
    console.error(error);
    return res.status(500).json({ error: "Failed to fetch review flags" });
  }
};

export const resolveFlag = async (req, res) => {
    try {
        const { id } = req.params;
        const { action } = req.body;
        const { resolveFlag: resolveFlagService } = await import("../services/flagService.js");
        const result = await resolveFlagService(id, action);
        return res.status(200).json({ success: true, flag: result });
    } catch (error) {
        console.error(error);
        return res.status(500).json({ error: "Failed to resolve flag" });
    }
};