def generate_explanation(result):
    expected = result.get("expected_fault", "Network fault detected.")
    evidence = result.get("show_output", "")
    concept = result.get("concept", "Network troubleshooting")
    fault = result.get("fault", "GENERAL_NETWORK_FAULT")

    command_map = {
        "VLAN_INACTIVE": "show vlan brief; show interfaces trunk",
        "DHCP_FAILURE": "show ip dhcp binding; show ip dhcp pool",
        "DNS_FAILURE": "show ip dns; verify DNS server reachability and client DNS settings",
        "ROUTING_FAILURE": "show ip route",
        "ACL_BLOCK": "show access-lists",
        "NAT_FAILURE": "show ip nat translations; show running-config",
        "INTERFACE_DOWN": "show interfaces status; show ip interface brief",
        "DUPLICATE_IP": "show ip arp",
        "WRONG_MASK": "show ip interface brief",
        "GATEWAY_MISMATCH": "verify host IP, subnet mask, and default gateway",
        "WIRELESS_FAILURE": "show wlan summary; verify SSID and security settings",
        "PHYSICAL_LINK": "show interfaces status; inspect cable and interface errors",
    }

    recommendation_map = {
        "VLAN_INACTIVE": "Activate the required VLAN, verify the access port, and ensure the VLAN is allowed across the trunk.",
        "DHCP_FAILURE": "Verify DHCP scope, server reachability, relay configuration, and client DHCP settings.",
        "DNS_FAILURE": "Verify the DNS server address, reachability, DNS service, and client resolver configuration.",
        "ROUTING_FAILURE": "Verify the routing table and add or correct the missing route.",
        "ACL_BLOCK": "Inspect the ACL and adjust the rule only after confirming the intended traffic policy.",
        "NAT_FAILURE": "Verify inside/outside interfaces, NAT rules, and translations.",
        "INTERFACE_DOWN": "Bring the required interface up and verify link status and configuration.",
        "DUPLICATE_IP": "Assign unique IP addresses and verify ARP entries after the correction.",
        "WRONG_MASK": "Correct the subnet mask and verify that the host and gateway are in the same subnet.",
        "GATEWAY_MISMATCH": "Correct the host default gateway so it matches the local subnet.",
        "WIRELESS_FAILURE": "Verify SSID, authentication, VLAN mapping, and wireless client association.",
        "PHYSICAL_LINK": "Inspect the cable, interface state, errors, and negotiated link parameters.",
    }

    confidence = "High" if result.get("severity") == "High" else "Medium"

    return {
        "root_cause": expected,
        "confidence": confidence,
        "summary": f"The supplied evidence is consistent with {expected}",
        "explanation": (
            f"The rule checker identified {fault}. "
            f"The case concept is {concept}. "
            f"Use the recommended verification command before applying a change."
        ),
        "evidence": evidence,
        "next_command": command_map.get(fault, "Review the relevant show-command output."),
        "recommendation": recommendation_map.get(
            fault,
            "Verify the evidence, confirm the suspected fault, then apply the smallest safe configuration change."
        ),
    }
