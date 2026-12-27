# Specification notes

Notes on [AIP-SPEC.md](../AIP-SPEC.md): the Internet-Draft revision it pairs with and where the two differ, and the reference identity provider's endpoints.

## Internet-Draft

**Internet-Draft.** This specification is also published as the individual Internet-Draft [draft-fane-opena2a-aip](https://datatracker.ietf.org/doc/draft-fane-opena2a-aip/). `draft-fane-opena2a-aip-04`, submitted 2026-10-06, is the current datatracker revision and pairs with 1.2.0-draft; the 1.2.0-draft entry in [CHANGELOG.md](../CHANGELOG.md) lists what that version changed. Its txt on the datatracker matches the txt in this repository; the xml in this repository has since dropped its `submissionType` attribute and tags its BCP 14 keywords. `AIP-SPEC.md` in this repository is 1.2.0-draft with later changes that no dated version and no draft revision carries yet; CHANGELOG.md lists them under Unreleased. The lists below say where it differs from that revision. The lists of changes were read on 2026-12-23 against every hunk of `git diff -U0 6d374c8 -- AIP-SPEC.md`, where `6d374c8` is the commit that made that revision's txt.

One statement of §6.1 was in the specification when that revision was made and is not in Section 7.1 of the draft:

- "AIP-conformant implementations MAY substitute their own per-factor scoring functions provided the factor set, weights, and 0.0-1.0 composite range remain unchanged"

Four parts of the specification have no counterpart in the draft, and none of them carries a BCP 14 keyword:

- §2.1 Relationship to A2A-IDF identity levels.
- §11 Integration Patterns.
- Appendix A, Reference Implementation.
- Appendix B, Relationship to ATP.

Six parts of the draft have no counterpart in the specification:

- Section 1, Introduction. The specification's abstract carries the list of protocols AIP is designed to complement and names the reference implementation, as that section does.
- Section 8, Portable Credential and Transparency Log. It states a requirement the specification does not: "A verifier that encounters a credential declaring an ML-DSA-65 signature MUST verify at least one ML-DSA-65 signature in addition to at least one Ed25519 signature."
- Section 13.5, Unverified Type and Declared-Purpose Fields. Its MUST NOT statements restate the §3.3 rule on the declared purpose and the §3.4 rule on the agent type.
- Appendix A, Related Work.
- Appendix B, Document History.
- Appendix C, Acknowledgments.

Seven changes made to the specification since that revision are to a requirement or its wording:

- §3.1 defines the agent ID as `aim_` followed by the base64url encoding of the first 12 bytes of the public key, the form `opena2a-cli identity create` prints, says an identity provider MAY instead assign its own identifier to an agent it registers, and says a verifier treats an agent ID of either kind as an opaque string and does not recompute it to authenticate the agent, where Section 4.1 of the draft gives the first eight hexadecimal characters of the SHA-256 digest of the public key. The examples in §3.3, §5.3, §7.1, §8.2 and §9.1 carry `aim_PUAXw-hDiVqStwqn`, an agent ID of that form, where the draft's examples carry `aim_7f3a9c2e`. §3.1 derives that agent ID in its example from the public key of the §5.1.2 `challenge-response-valid` fixture, and the §3.3 example abbreviates the same key in `publicKey`, where Section 4.3 of the draft shows `ed25519:x8Kp2mN...4RqW` and its Section 4.1 shows no key. A paragraph under the §3.1 example says what the text dated 2026-10-06 specified and that the earlier rule gives `aim_39f713d0` for that key.
- §3.3 gives the agent ID and name in the identity file the keys `agentId` and `agentName`, under which `opena2a-cli identity create` writes them, where Section 4.3 of the draft gives `id` and `name`. A paragraph under the example says the text dated 2026-10-06 named the keys `id` and `name`.
- §5.1.4 says that every check reads the challenge body, requires the five fields the response echoes to equal the challenge body's, and gives the trusted-issuer check the reject category `UNTRUSTED_ISSUER`; before the checks, it says a relying party MUST reject as `PARSE_ERROR` a body that is not a JSON object, a body in which an object has two members with the same name, a body that has a member whose name is not defined for that body or lacks one that is, a body in which a defined member holds a value that is not a JSON string, and a challenge body whose `issuedAt` or `expiresAt` is not in the RFC 3339 date-time form the section states. That form is narrower than RFC 3339's: it takes an upper-case `T` and `Z` only, no leap second `60`, and an instant in the years `0000` to `9999` in UTC, and the response's `issuedAt`, `expiresAt` and `signedAt` are not tested for it. §5.1.4 also says an identity provider MUST NOT emit a challenge body, and an agent MUST NOT emit a response body, that those rules reject. It compares member names and the echoed fields code point for code point after JSON escape sequences are resolved, so an echo that writes the same instant in another form, such as `+00:00` in place of `Z`, fails check 1 as `SIGNATURE_INVALID`, and it compares `issuerDid` code point for code point with each entry of the trusted-issuer set, which trusts no issuer when it has no entry. It numbers its rules as checks, so its statement that a transcript MUST NOT be accepted on the signature alone reads "check 1" where it had read "step 1" and Section 6.1.4 of the draft reads "rule 1". §5.1.3 says a verifier MUST resolve the agent's key for the challenge body's `agentDid`, where the draft says "the claimed" `agentDid`, and drops a fraction of a second, not rounding it, when it normalizes `issuedAt` and `expiresAt` to second precision for the signed bytes; it says the normalized form writes the years `0000` to `9999` only. Sections 6.1.3 and 6.1.4 of the draft carry none of the other rules in this item.
- §5.4 says a JWT access token's lifetime SHOULD NOT exceed 2 hours, where Section 6.4 of the draft gives JWT bearer tokens "a one-hour time-to-live".
- §6.1 no longer says "Implementers substituting their own scoring functions SHOULD NOT treat the stubbed factors as validated by the reference implementation until it measures them", a statement that was in the specification when that revision was made and that Section 7.1 of the draft does not carry either. The statement applied until the reference implementation measured compliance, drift detection and user feedback, and it now has a scoring function for each.
- §10.1 says a provider MUST NOT declare `conformanceLevel` 2 or higher in its discovery document unless its `providerDid` is a `did:web` identifier whose DID Document resolves and holds the document's `publicKey`, it serves every endpoint the document lists, and a complete authenticated Section 5.1 exchange has been made with an isolated partner identity; that a provider short of those declares 1; and that a relying party MUST NOT treat the declared level as evidence. It also says the reference provider's document, captured on 2026-10-16, declares 2 and that the provider does not meet Level 2. Section 12 of the draft shows `conformanceLevel` in its sample and sets no condition on its value.
- §12.1 reads "MUST NOT be transmitted" where Section 13.1 of the draft reads "MUST NEVER be transmitted". This change is editorial.

Eleven changes made since that revision are informative:

- A version note above the abstract says the text is 1.2.0-draft with changes made after that version was dated, and names §3.1, §3.3, §5.1.3, §5.1.4, §5.4 and §10.1 as the changed requirements.
- The naming note gives each author of draft-aip-agent-identity-protocol-00 their own affiliation, James Cao (Montcao) and Carlos Eduardo Arango Gutierrez (NVIDIA), where it had given both the second one. The draft cites that document in its Appendix A, Related Work, and its reference gives the authors as "Cao and Arango". The naming note links `docs/naming-and-prior-art.md` for the prior-art list and OpenA2A's position, where it had linked the repository README.
- Each line of the abstract's list of protocols AIP is designed to complement ends with an implementation status, which Section 1 of the draft does not give. The sentence above the list defines the statuses, dates them 2026-10-11 and says they are informative.
- §3.2 says the reference implementation will issue `did:web:aim.opena2a.org:agents:<uuid>` and identify itself as `did:web:aim.opena2a.org`, where it had said it does, as Section 4.2 of the draft still says, and that until then it issues the deprecated alias form. §10.1 says its discovery sample shows the target form, gives the `providerDid` the reference provider reported on 2026-10-11, `did:aip:provider_opena2a`, and says that document carried no `publicKey`; Section 12 of the draft carries the sample without that note. §3.2 also lists the registered `did:opena2a` type prefixes as Section 3.2 of `did-method-opena2a` registers them, `registry`, `authority`, `publisher`, `agent`, `mcp_server`, `ai_tool`, `llm` and `skill`, and says that section names `a2a_agent` a deprecated alias of `agent`, where it had listed `a2a_agent` as a registered type and had left out `registry`; Section 4.2 of the draft lists no type prefix and says they are registered in that specification.
- §3.3 carries a reference implementation status note, which Section 4.3 of the draft does not.
- §5.1 says that for each case §5.1.5 names, a transcript that verifies against that section produces the same verdict as the conformance suite's reference verifiers, where Section 6.1 of the draft says so of every transcript that verifies against it.
- §5.1.5 adds a response whose echo differs from the challenge body, and an untrusted issuer, to the fixture cases it names. Section 6.1.5 of the draft names the valid, wrong-key, stale-challenge and nonce-replay cases only.
- §6.1 says the reference implementation implements algorithm version 1 of the 9-factor algorithm, without the unscored state and the `algorithmVersion`, `scoreStatus` and `includedWeight` fields that version 2 adds, where it had said the 9-factor algorithm is implemented in the reference implementation. Its per-factor implementation status paragraph says all nine factors have scoring functions, where it had said six were measured and compliance, drift detection and user feedback were stubbed. A composition implementation status paragraph says the reference implementation publishes a composite for every agent, including one with no verification events, that its calculator and score type carry no `algorithmVersion`, `scoreStatus` or `includedWeight`, and that building them, and running the conformance suite's trust-score fixtures in the reference implementation's tests, is work for the reference implementation's repository. §5.3 says verification events are the data for the verification status, uptime and action success rate factors, so that an agent with none is unscored, and carries a reference implementation status note that says the reference implementation gives that agent a number; Section 6.3 of the draft says neither. The §6.1 example of an agent with no verification events names compliance, drift detection and user feedback as the other unmeasured factors, as Section 7.1 of the draft does, where it had called them the proposed factors. Section 7.1 of the draft names no reference implementation.
- §9.1 carries a reference implementation status note, which Section 11.1 of the draft does not.
- §14 lists RFC 3339, RFC 4648, RFC 6749, RFC 7523, RFC 8259 and RFC 8785, which the text cites and the list had omitted. Section 15 of the draft lists RFC 3339, RFC 4648 and RFC 8785, and does not cite the other three: only the OpenID Connect status line in the abstract cites RFC 6749 and RFC 7523, and only §5.1.4 cites RFC 8259, where it rejects a body in which an object has two members with the same name, a rule the draft does not carry.
- Appendix A says the reference implementation targets Conformance Level 2 and does not meet it yet, where it had said the reference implementation was "at Conformance Level 2". The draft's appendices are Related Work, Document History and Acknowledgments, so it has no counterpart of Appendix A or of the A.1 table.

Five more changes made since that revision are informative too, each to a row of the Appendix A.1 table:

- Appendix A.1 marks its row for §5 Verification Partial, where it had Shipped, and says the §5.1 exchange is not served.
- Appendix A.1 marks its row for §6 Trust Scoring Partial, where it had Shipped, and says the reference implementation is at algorithm version 1 and does not implement the unscored state or the `algorithmVersion`, `scoreStatus` and `includedWeight` fields of version 2.
- Appendix A.1 says in its row for §3 Agent Identity that the provider assigns each agent a UUID and that `opena2a-cli identity create` derives the §3.1 agent ID.
- Appendix A.1 dates its notes on §3 Hybrid PQC signing, §6.5 ATP integration and Local offline verification 2026-10-11. The §3 Hybrid PQC signing row says the reference implementation signs no ATC and its issuance route asks the Registry to sign, where it had named an Ed25519-only issuer with no production callers. The §6.5 row marks ATP integration Partial, where it had Not yet integrated. The Local offline verification row names the TypeScript and Java SDK verifiers, where it had said none of the TypeScript, Python and Java SDKs ships one.
- Appendix A.1 marks its row for §4 Capabilities Partial, where it had Shipped, and says that when a verified agent that holds at least one granted capability, and is not marked compromised, requests a capability outside its grants, the reference implementation subtracts 10% from the agent's trust score if it blocks the request and 5% if it lets it through, where §4.4 sets the penalty by severity, and that it does not reserve the §4.2 namespaces `payment` and `agent`.

One more change made since that revision is informative too, to an example that quoted commands the CLI does not have:

- §11.4 describes the trust-threshold step of a CI/CD pipeline as a flow and shows `identity create --name deploy-agent` as the step the CLI runs, where it had quoted `identity check-trust`, its `--min-score` option, `identity create --type` and `identity verify --name`, which `opena2a-cli` 0.10.13 does not have. It says the step as shown stores the identity on the runner, not registered with an identity provider and with its private key not encrypted at rest, and that `identity create` given `--server` and `--api-key` registers the identity without `opena2a login`. The draft has no section of integration patterns, so it has no counterpart of §11.4.

## Reference provider

These commands continue the README [Quick Start](../README.md#quick-start): "the identity created above" is the one its first command creates.

```bash
# Discover an identity provider
curl https://aim.opena2a.org/.well-known/aip

# Resolve an agent's DID document. The identifier printed is the deprecated pre-1.1
# alias form, the one the reference resolver answers as of 2026-09-08; the specified
# form is did:web:aim.opena2a.org:agents:<agent-uuid> (AIP-SPEC 3.2) and its did.json
# route is not served. This answers only for an agent registered with this
# provider; without opena2a login, the identity created above is stored locally and
# is not registered. <agent-uuid> is a placeholder: as printed the request returns
# 400 invalid_agent_id, and a UUID the provider has not issued returns 404 did_not_found.
curl "https://aim.opena2a.org/api/v1/did/did:aip:aim_<agent-uuid>"
```

On 2026-09-02 both `https://aim.opena2a.org/.well-known/aip` and `https://api.aim.opena2a.org/.well-known/aip` answered HTTP 200 with the provider's discovery document; that is a dated measurement, and the discovery command above is how to check the current state.
