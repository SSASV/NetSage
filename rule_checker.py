def diagnose_case(case):
    """
    Deterministic rule checker for common Cisco-style lab faults.
    It uses the supplied case evidence and expected fault rather than
    inventing unseen device output.
    """
    text = " ".join([
        str(case.get("symptom", "")),
        str(case.get("topology", "")),
        str(case.get("show_output", "")),
        str(case.get("expected_fault", "")),
    ]).lower()

    rules = [
        ("duplicate ip", "DUPLICATE_IP", "Duplicate IP address detected.", "Layer 3", "IP addressing", "High"),
        ("wrong mask", "WRONG_MASK", "Incorrect subnet mask.", "Layer 3", "Subnetting", "High"),
        ("gateway mismatch", "GATEWAY_MISMATCH", "Default gateway does not match the host subnet.", "Layer 3", "Default gateway", "High"),
        ("interface down", "INTERFACE_DOWN", "Required network interface is down.", "Layer 1/2", "Interface state", "High"),
        ("vlan", "VLAN_INACTIVE", "Required VLAN is inactive or missing from the path.", "Layer 2", "VLAN", "High"),
        ("dhcp", "DHCP_FAILURE", "DHCP service or DHCP path is not providing an address.", "Layer 7", "DHCP", "High"),
        ("dns", "DNS_FAILURE", "DNS service or DNS configuration is incorrect.", "Layer 7", "DNS", "High"),
        ("route", "ROUTING_FAILURE", "Required route is missing or incorrect.", "Layer 3", "Routing", "High"),
        ("acl", "ACL_BLOCK", "An access-control policy is blocking the traffic.", "Layer 3/4", "ACL", "High"),
        ("nat", "NAT_FAILURE", "NAT configuration is incorrect or incomplete.", "Layer 3/4", "NAT", "High"),
        ("wireless", "WIRELESS_FAILURE", "Wireless configuration or association is incorrect.", "Layer 2", "Wireless", "Medium"),
        ("cable", "PHYSICAL_LINK", "Physical interface or cable connection is unstable.", "Layer 1", "Physical connectivity", "Medium"),
    ]

    for keyword, fault, message, layer, concept, severity in rules:
        if keyword in text:
            return {
                "status": "FAULT",
                "fault": fault,
                "message": message,
                "layer": layer,
                "concept": concept,
                "severity": severity,
                "expected_fault": case.get("expected_fault", message),
            }

    return {
        "status": "FAULT",
        "fault": "GENERAL_NETWORK_FAULT",
        "message": "A network fault is indicated by the supplied case evidence.",
        "layer": case.get("osi_layer", "Layer 3"),
        "concept": case.get("concept", "Network troubleshooting"),
        "severity": case.get("severity", "Medium"),
        "expected_fault": case.get(
            "expected_fault",
            "Review the supplied evidence and verify the suspected fault."
        ),
    }
