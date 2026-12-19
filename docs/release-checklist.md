# Release checklist — maintainer review required

- Confirm license, ownership, maintainers, contribution rights and private security contact.
- Review every product's attribution, contract, release history, supported versions, effects, dependencies and exact source revision.
- Establish an approved release baseline and perform dependency resolution and version checks; the current scripts do not implement the complete release contract.
- Run offline tests, build both indexes and verify no drift, then generate packages from the selected source commit. Validate source and resources and review all packaged instructions.
- Record actual assistant discovery and behavior observations per environment or leave compatibility untested. Review missing blocking decisions and external write authorization.
- Pin a verified marketplace plugin index and approved skill selection; confirm license and redistribution terms. Publish no fixture prices.
- Generate a release manifest after source commits exist. Review immutable references, selection and artifact hashes. Publishing, creating tags and changing repository permissions require separate authorization.
