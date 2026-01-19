
import hvac
import os

def get_secret(secret_path, key):
    client = hvac.Client(url=os.environ.get('VAULT_ADDR','http://127.0.0.1:8200'),
                         token=os.environ.get('VAULT_TOKEN',''))
    read_response = client.secrets.kv.v2.read_secret_version(path=secret_path)
    return read_response['data']['data'].get(key)

if __name__=='__main__':
    secret = get_secret('secret/data/motherai','api_key')
    print('Retrieved secret:', secret)
