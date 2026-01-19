
# HashiCorp Vault Integration

1. Install Vault and start in dev or production mode.
2. Enable KV secrets engine:
   vault secrets enable -version=2 kv
3. Write secret:
   vault kv put kv/motherai api_key=supersecret
4. Export environment:
   export VAULT_ADDR='http://127.0.0.1:8200'
   export VAULT_TOKEN='<your token>'
5. Run example:
   python vault_example.py
