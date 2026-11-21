"""
agents/compliance_items.py — what a privacy policy must state, per regulation, and the prompts that ask about it.

Each item is one thing a reader can find (or not find) in the policy text:
    key         short id, unique inside a regulation (the full id is "gdpr.<key>")
    title       the label shown to the user
    citation    the article it comes from
    requirement what the passage must contain (given to the model)
    statement   the same idea as a claim, used by the second support check

The prompts were developed on seven policies and then frozen and tested on four others (see learnings.md).
"""
from __future__ import annotations

from typing import Dict, List, NamedTuple


class Item(NamedTuple):
    key: str
    title: str
    citation: str
    requirement: str
    statement: str


GDPR = [
    Item("controller", "Controller identity", "GDPR Art 13(1)(a)",
         "Who the company is for GDPR purposes: the policy says the company (or a named entity) is the data controller / the responsible company for the personal data.",
         "The policy names the company that is the data controller."),
    Item("contact", "Contact details", "GDPR Art 13(1)(a)",
         "A way to contact the company about personal data (an email, postal address or contact form actually given in the passage).",
         "The passage gives a way to contact the company."),
    Item("dpo", "Data protection officer", "GDPR Art 13(1)(b)",
         "Contact details of a data protection officer (DPO). A general privacy email is not enough.",
         "The passage gives contact details of a data protection officer."),
    Item("purposes", "Purposes of processing", "GDPR Art 13(1)(c)",
         "What personal data is used for: the passage must name actual purposes (not just say that purposes follow).",
         "The passage states what personal data is used for."),
    Item("legal_basis", "Legal basis", "GDPR Art 13(1)(c)",
         "A legal basis for processing, named as such (consent, contract, legitimate interests, legal obligation...). Saying only that 'we rely on legal bases' is not enough.",
         "The passage names a legal basis for processing personal data."),
    Item("recipients", "Recipients", "GDPR Art 13(1)(e)",
         "Who personal data is shared with: the passage must name recipients or categories of recipients (service providers, affiliates, advertisers, authorities...).",
         "The passage names who personal data is shared with."),
    Item("transfers_outside", "Transfers outside the EEA", "GDPR Art 13(1)(f)",
         "The policy says personal data is transferred outside the EU/EEA (or outside the user's country).",
         "The passage says personal data is transferred outside the EEA or the user's country."),
    Item("transfers_safeguard", "Transfer safeguards", "GDPR Art 13(1)(f)",
         "The policy names a safeguard for those transfers (adequacy decision, standard contractual clauses, binding corporate rules, certification...).",
         "The passage names a safeguard for international data transfers."),
    Item("retention", "Retention period", "GDPR Art 13(2)(a)",
         "How long personal data is kept, or the criteria used to decide.",
         "The passage says how long personal data is kept or how that is decided."),
    Item("rights", "Data subject rights", "GDPR Art 13(2)(b)",
         "The passage lists the individual's rights (access, correction, erasure, restriction, portability, objection).",
         "The passage lists the rights users have over their personal data."),
    Item("withdraw_consent", "Right to withdraw consent", "GDPR Art 13(2)(c)",
         "The right to withdraw consent (not just to opt out of marketing).",
         "The passage says users can withdraw their consent."),
    Item("complaint", "Right to complain", "GDPR Art 13(2)(d)",
         "The right to complain to a supervisory / data protection authority.",
         "The passage says users can complain to a supervisory or data protection authority."),
    Item("obligation", "Required or optional data", "GDPR Art 13(2)(e)",
         "Whether giving personal data is required by law or contract, and what happens if it is not given.",
         "The passage says whether providing personal data is required by law or contract."),
    Item("automated", "Automated decisions", "GDPR Art 13(2)(f)",
         "Whether automated decision-making or profiling with significant effects takes place (the policy may say yes or say no).",
         "The passage states whether automated decision-making or profiling takes place."),
]

CCPA = [
    Item("categories_collected", "Categories collected", "CCPA 1798.110(c)(1)",
         "The categories of personal information the business collects (for example identifiers, contact data, commercial or purchase data, internet activity, geolocation, inferences). The passage must name categories.",
         "The passage names the categories of personal information collected."),
    Item("sources", "Sources of data", "CCPA 1798.110(c)(2)",
         "The categories of sources the personal information is collected from (directly from the consumer, from devices, from third parties, from public sources...).",
         "The passage names the sources personal information is collected from."),
    Item("purposes", "Purposes of use", "CCPA 1798.110(c)(3)",
         "The business or commercial purposes for collecting, selling or sharing personal information. The passage must name actual purposes.",
         "The passage states the purposes for which personal information is collected or used."),
    Item("disclosed_to", "Who it is disclosed to", "CCPA 1798.115",
         "The categories of third parties to whom personal information is disclosed, or the categories of personal information disclosed for a business purpose.",
         "The passage names categories of third parties personal information is disclosed to."),
    Item("sell_share_statement", "Sale or sharing statement", "CCPA 1798.115(c)",
         "A statement of whether the business sells or shares personal information with third parties for advertising (a clear yes or a clear no).",
         "The passage states whether personal information is sold or shared."),
    Item("opt_out_right", "Right to opt out", "CCPA 1798.120",
         "The consumer's right to opt out of the sale or sharing of personal information, and how to do it (a link, setting or request method).",
         "The passage says consumers can opt out of the sale or sharing of personal information."),
    Item("right_know", "Right to know", "CCPA 1798.110",
         "The right to know / access the categories and specific pieces of personal information collected about the consumer.",
         "The passage says consumers can request to know or access the personal information collected about them."),
    Item("right_delete", "Right to delete", "CCPA 1798.105",
         "The right to request deletion of personal information.",
         "The passage says consumers can request deletion of their personal information."),
    Item("right_correct", "Right to correct", "CCPA 1798.106",
         "The right to request correction of inaccurate personal information.",
         "The passage says consumers can request correction of inaccurate personal information."),
    Item("limit_sensitive", "Sensitive information", "CCPA 1798.121",
         "The right to limit the use and disclosure of sensitive personal information, or a statement of how sensitive personal information is used.",
         "The passage addresses limiting the use or disclosure of sensitive personal information."),
    Item("non_discrimination", "Non-discrimination", "CCPA 1798.125",
         "A statement that the business will not discriminate or retaliate against consumers for exercising their rights.",
         "The passage says consumers will not be discriminated against for exercising their rights."),
    Item("how_to_request", "How to submit a request", "CCPA 1798.130(a)(1)",
         "How consumers submit requests: at least one concrete method given (web form or portal link, email address, toll-free number).",
         "The passage gives a concrete method for submitting privacy requests."),
    Item("retention", "Retention period", "CCPA 1798.100(a)(3)",
         "How long each category of personal information is kept, or the criteria used to decide.",
         "The passage says how long personal information is kept or how that is decided."),
    Item("last_updated", "Last updated date", "CCPA 1798.130(a)(5)",
         "The date the policy was last updated or became effective.",
         "The passage gives the date the policy was last updated."),
]

REGULATIONS: Dict[str, dict] = {
    "GDPR": {"name": "GDPR Article 13", "items": GDPR},
    "CCPA": {"name": "the California Consumer Privacy Act (CCPA/CPRA) privacy-policy content requirements", "items": CCPA},
}


def item_id(regulation: str, key: str) -> str:
    return f"{regulation.lower()}.{key}"


def items_for(regulation: str) -> List[Item]:
    return REGULATIONS[regulation]["items"]


ANNOTATE = """You are checking a privacy policy against the transparency items of {reg}.
Answer ONLY from the policy text below. Do not use outside knowledge about the company.

For each item, decide:
- "disclosed": the policy itself states it.
- "not_found": the policy does not state it. A vague or general sentence that does not actually cover the item is "not_found".

For every "disclosed" item, copy ONE passage from the policy that by itself proves the item, exactly as written (at most 60 words, no changes, no ellipses). The passage must contain the specifics, not just a heading or a lead-in sentence that introduces a list: if the specifics are in a list, copy the list items. For "not_found" leave the quote empty.

Items:
{items}

Return JSON only: {{"items": [{{"id": "...", "status": "disclosed" or "not_found", "quote": "..."}}]}} with one entry for every item id, in the same order.

<policy>
{policy}
</policy>"""

RETRY = """You are checking a privacy policy against {reg}. Below are, for each item, the passages of the policy that look most relevant. Use ONLY these passages.

For each item: if one passage states it, answer "disclosed" and copy the proving part exactly as written (at most 60 words, no changes, no ellipses; the part must contain the specifics). If none does, answer "not_found" with an empty quote.

{blocks}

Return JSON only: {{"items": [{{"id": "...", "status": "disclosed" or "not_found", "quote": "..."}}]}} with one entry per item id.
"""

CHECK_A = """For each numbered case you get an ITEM and a PASSAGE copied from a privacy policy. Decide whether the PASSAGE, read on its own, states the ITEM.
Answer "yes" only if the passage itself contains it. Answer "no" if the passage is about something else, is only a lead-in or heading, or leaves the specifics out.

{cases}

Return JSON only: {{"answers": [{{"n": 1, "supports": "yes" or "no"}}, ...]}} with one entry per case."""

CHECK_B = """Below are numbered cases. Each has a STATEMENT and a PASSAGE from a privacy policy. Using only the PASSAGE, is the STATEMENT true?
"true" only if the passage itself says it. "false" if the passage does not say it, is a heading or lead-in, or is about something different.

{cases}

Return JSON only: {{"answers": [{{"n": 1, "verdict": "true" or "false"}}, ...]}} with one entry per case."""
