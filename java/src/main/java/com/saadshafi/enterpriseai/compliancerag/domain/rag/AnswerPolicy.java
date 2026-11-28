package com.saadshafi.enterpriseai.compliancerag.domain.rag;

import java.util.List;

/** Enforces the answer contract: grounded answers must cite sources; length is capped. */
public final class AnswerPolicy {

    public static final String SAFE_REFUSAL =
            "I don't know based on the policies available to you. Please contact the compliance team.";
    private final int maxChars;

    public AnswerPolicy(int maxChars) {
        if (maxChars < 100) {
            throw new IllegalArgumentException("maxChars too small");
        }
        this.maxChars = maxChars;
    }

    public record PolicyAnswer(String text, List<String> citations, boolean refused) {
    }

    public PolicyAnswer enforce(String text, List<String> citations, boolean refused) {
        if (refused || text == null || text.isBlank() || citations == null || citations.isEmpty()) {
            return new PolicyAnswer(SAFE_REFUSAL, List.of(), true);
        }
        String capped = text.length() > maxChars ? text.substring(0, maxChars - 3) + "..." : text;
        return new PolicyAnswer(capped, List.copyOf(citations), false);
    }
}
