import urllib.request
import json
import urllib.error

base_url = "http://127.0.0.1:8000"

def test_high_risk():
    print("--- Test 1: High Risk Plan ---")
    payload = {
        "text_plan": "Build a massive microservices crypto banking app with payment gateways, OAuth, custom blockchain bridges, real-time analytics, and AI fraud detection in 5 days with 2 junior developers.",
        "team_size": 2,
        "dev_exp_index": 2.0,
        "deadline_days": 5
    }
    req = urllib.request.Request(f"{base_url}/analyze-plan", data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            print(f"Risk Percentage: {data['risk_percentage']}")
            print(f"Feasibility: {data['feasibility_level']}")
            print(f"Mitigation Plan returned: {data['mitigation_plan'] is not None}")
            print(f"Bottlenecks: {data['bottlenecks']}")
            
            assert data['risk_percentage'] > 60.0, "Risk should be > 60%"
            assert data['feasibility_level'] == "Low", "Feasibility should be Low"
            assert data['mitigation_plan'] is not None, "Mitigation plan should not be None"
            print("✅ Test 1 Passed!")
    except Exception as e:
        print(f"❌ Test 1 Failed: {e}")

def test_low_risk():
    print("\n--- Test 2: Low Risk Plan ---")
    payload = {
        "text_plan": "Build a simple static portfolio website with 2 pages and a contact form in 30 days with 4 developers.",
        "team_size": 4,
        "dev_exp_index": 8.0,
        "deadline_days": 30
    }
    req = urllib.request.Request(f"{base_url}/analyze-plan", data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            print(f"Risk Percentage: {data['risk_percentage']}")
            print(f"Feasibility: {data['feasibility_level']}")
            
            assert data['risk_percentage'] < 40.0, f"Risk {data['risk_percentage']} should be < 40%"
            assert data['feasibility_level'] == "High", "Feasibility should be High"
            print("✅ Test 2 Passed!")
    except Exception as e:
        print(f"❌ Test 2 Failed: {e}")

def test_all_endpoints():
    print("\n--- Test 3: All Endpoints Status ---")
    endpoints = [
        ("GET", "/health", None),
        ("POST", "/predict-risk", {"team_size": 4, "dev_exp_index": 3.0, "deadline_days": 15, "feature_count": 30, "api_deps": 8, "tech_stack_match": 0.4}),
        ("POST", "/analyze-repo", {}),
        ("POST", "/analyze-plan", {"text_plan": "test"})
    ]
    
    for method, path, payload in endpoints:
        if method == "GET":
            req = urllib.request.Request(f"{base_url}{path}")
        else:
            req = urllib.request.Request(f"{base_url}{path}", data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'}, method="POST")
            
        try:
            with urllib.request.urlopen(req) as response:
                print(f"{method} {path} - Status: {response.status}")
        except urllib.error.HTTPError as e:
            print(f"{method} {path} - Status: {e.code} (Error)")
        except Exception as e:
            print(f"{method} {path} - Error: {e}")

if __name__ == "__main__":
    test_high_risk()
    test_low_risk()
    test_all_endpoints()
