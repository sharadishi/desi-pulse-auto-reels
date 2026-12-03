"""
scripts/connect_instagram.py
Helper tool to automatically verify a Meta Graph API Access Token,
discover the Instagram Business Account ID for @desi.pulse09,
and bind them directly into config.yaml.
"""

import os
import sys
import yaml
import requests
import argparse

CONFIG_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "config.yaml"))

def verify_and_bind_token(token: str, target_handle: str = "desi.pulse09"):
    print(f"\n[Meta API] Connecting to Graph API with provided Access Token...")
    
    # 1. Fetch connected Facebook Pages and linked Instagram Business Accounts
    url = f"https://graph.facebook.com/v19.0/me/accounts"
    params = {
        "access_token": token,
        "fields": "id,name,instagram_business_account{id,username}"
    }
    
    try:
        res = requests.get(url, params=params, timeout=15)
        data = res.json()
    except Exception as e:
        print(f"[Error] Failed to reach Meta Graph API: {e}")
        return False

    if "error" in data:
        err = data["error"]
        print(f"\n[Meta API Error] Code {err.get('code')}: {err.get('message')}")
        print("Tip: Make sure permissions 'instagram_basic', 'instagram_content_publish', and 'pages_show_list' are checked in Graph API Explorer.")
        return False

    pages = data.get("data", [])
    matched_account_id = None
    discovered_accounts = []

    for p in pages:
        page_name = p.get("name")
        ig_biz = p.get("instagram_business_account")
        if ig_biz:
            ig_id = ig_biz.get("id")
            ig_username = ig_biz.get("username", "")
            discovered_accounts.append((page_name, ig_username, ig_id))
            if target_handle.lower() in ig_username.lower() or not matched_account_id:
                matched_account_id = ig_id

    # Fallback: discover IG Business Account IDs directly from token granular_scopes
    if not matched_account_id:
        try:
            dbg_res = requests.get(
                "https://graph.facebook.com/v19.0/debug_token",
                params={"input_token": token, "access_token": token},
                timeout=15
            ).json()
            candidate_ids = []
            for scope_obj in dbg_res.get("data", {}).get("granular_scopes", []):
                for tid in scope_obj.get("target_ids", []):
                    if tid not in candidate_ids:
                        candidate_ids.append(tid)

            for ig_id in candidate_ids:
                ig_info = requests.get(
                    f"https://graph.facebook.com/v19.0/{ig_id}",
                    params={"fields": "id,username,name", "access_token": token},
                    timeout=15
                ).json()
                if "id" in ig_info:
                    ig_username = ig_info.get("username", "")
                    discovered_accounts.append((ig_info.get("name", "Instagram Account"), ig_username, ig_info["id"]))
                    if target_handle.lower() in ig_username.lower() or not matched_account_id:
                        matched_account_id = ig_info["id"]
        except Exception as e:
            print(f"[Meta API Warning] Granular scope fallback failed: {e}")

    if not matched_account_id:
        print("\n[Meta API Warning] No Instagram Business Account found linked to this token.")
        print("Ensure your Instagram account is switched to Creator/Business and selected during token generation.")
        return False

    print("\n[Meta API Success] Discovered Instagram Accounts:")
    for pname, u_name, acc_id in discovered_accounts:
        active_mark = " (MATCHED)" if acc_id == matched_account_id else ""
        print(f"  * Source: '{pname}' -> @{u_name} [ID: {acc_id}]{active_mark}")

    # 2. Update config.yaml
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f) or {}

        config.setdefault("publishing", {}).setdefault("instagram_api", {})
        config["publishing"]["instagram_api"]["access_token"] = token
        config["publishing"]["instagram_api"]["instagram_account_id"] = matched_account_id

        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            yaml.dump(config, f, default_flow_style=False, sort_keys=False)

        print(f"\n[Config Updated] Successfully bound token & Instagram Account ID ({matched_account_id}) into:")
        print(f"  {CONFIG_PATH}")
        print("\nPipeline is now fully connected and ready for live Reels publishing!")
        return True
    else:
        print(f"[Error] config.yaml not found at {CONFIG_PATH}")
        return False

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Connect Meta Graph API to Clips Kitty Pipeline")
    parser.add_argument("--token", required=True, help="Meta User or Page Access Token (starts with EAA...)")
    parser.add_argument("--handle", default="desi.pulse09", help="Target Instagram handle")
    args = parser.parse_args()

    verify_and_bind_token(args.token, args.handle)
