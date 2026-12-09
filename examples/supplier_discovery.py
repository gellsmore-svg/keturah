"""Read-only discovery of real local supplier operations."""

from keturah import Registry, capability, manifest

SCHEMA = {
    "type": "object",
    "properties": {"source": {"type": "string", "enum": ["fixture"]}},
    "required": ["source"],
    "additionalProperties": False,
}


def supplier_catalogue(engine, principal, source_ref):
    from milcah.contract import validate_specialist_request
    from tirzah.experimental.consumer import Unavailable

    def read_source(source):
        if source != "fixture":
            raise Unavailable("Requested material is unavailable.")
        return engine.read(principal, source_ref)

    def validate_request(request):
        return {"findings": validate_specialist_request(request)}

    registry = Registry([
        manifest("tirzah", version="experimental-v1", capabilities=[
            capability("read_source", "Read the host-provided fixture source", input_schema=SCHEMA),
        ]),
        manifest("milcah", capabilities=[
            capability("validate_request", "Validate a request to the specialist",
                       input_schema={"type": "object", "properties": {"request": {"type": "object"}},
                                     "required": ["request"], "additionalProperties": False}),
        ]),
    ])
    handlers = {"tirzah.read_source": read_source, "milcah.validate_request": validate_request}
    return registry, handlers
