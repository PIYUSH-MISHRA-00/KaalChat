# KaalChat CLI Tools
# Command-line interface for KaalChat operations using Kaalka v5.0.0

import click
import asyncio
import json
import base64
import os
from pathlib import Path
from typing import Optional, Dict, Any
import sys

# Add parent directory to path to import kaalka_adapter
sys.path.append(str(Path(__file__).parent.parent / "server" / "fastapi_kaalchat" / "app"))

try:
    from kaalka import encrypt, decrypt
    KAALKA_AVAILABLE = True
except ImportError:
    click.echo("⚠️  Kaalka package not found. Install with: pip install kaalka", err=True)
    KAALKA_AVAILABLE = False

@click.group()
@click.version_option(version='1.0.0', prog_name='KaalChat CLI')
def cli():
    """
    KaalChat CLI v1.0.0 - Secure messaging with Kaalka encryption
    
    This CLI provides tools for envelope operations, file encryption,
    and vault management using ONLY Kaalka v5.0.0 encryption.
    
    Security Constraint: NO external crypto libraries allowed.
    """
    if not KAALKA_AVAILABLE:
        click.echo("❌ Kaalka package required. Exiting.", err=True)
        sys.exit(1)

@cli.group()
def envelope():
    """Envelope encryption/decryption operations"""
    pass

@cli.group()
def file():
    """File encryption/decryption operations"""
    pass

@cli.group()
def vault():
    """Vault management operations"""
    pass

@envelope.command()
@click.argument('plaintext')
@click.option('--sender-id', required=True, help='Sender identifier')
@click.option('--receiver-id', required=True, help='Receiver identifier')
@click.option('--timestamp', help='Custom timestamp (ISO format)')
@click.option('--output', '-o', help='Output file path')
def encrypt(plaintext: str, sender_id: str, receiver_id: str, timestamp: Optional[str], output: Optional[str]):
    """Encrypt plaintext into Kaalka envelope"""
    try:
        from datetime import datetime
        
        # Use provided timestamp or current time
        ts = timestamp or datetime.utcnow().isoformat()
        
        # Create envelope structure (simplified for CLI)
        envelope_data = {
            'senderId': sender_id,
            'receiverId': receiver_id,
            'timestamp': ts,
            'window': 5,  # 5 minute window
            'seq': 1,     # Sequence number
        }
        
        # Encrypt the plaintext using Kaalka
        if KAALKA_AVAILABLE:
            encrypted_content = encrypt(plaintext, time_key=ts)
            
            # Create seal (simplified - in production use proper Kaalka seal)
            seal_data = f"{sender_id}:{receiver_id}:{ts}"
            seal = encrypt(seal_data, time_key=f"seal_{ts}")
            
            envelope_data.update({
                'ciphertext': encrypted_content,
                'seal': seal
            })
        else:
            raise click.ClickException("Kaalka package not available")
        
        # Output envelope
        envelope_json = json.dumps(envelope_data, indent=2)
        
        if output:
            with open(output, 'w') as f:
                f.write(envelope_json)
            click.echo(f"✅ Envelope encrypted and saved to: {output}")
        else:
            click.echo("📧 Encrypted Envelope:")
            click.echo(envelope_json)
            
    except Exception as e:
        raise click.ClickException(f"Encryption failed: {e}")

@envelope.command()
@click.argument('envelope_file', type=click.Path(exists=True))
@click.option('--receiver-id', required=True, help='Receiver identifier (for verification)')
@click.option('--output', '-o', help='Output file path for decrypted text')
def decrypt(envelope_file: str, receiver_id: str, output: Optional[str]):
    """Decrypt Kaalka envelope"""
    try:
        # Load envelope
        with open(envelope_file, 'r') as f:
            envelope = json.load(f)
        
        # Verify receiver ID
        if envelope.get('receiverId') != receiver_id:
            raise click.ClickException("Receiver ID mismatch")
        
        # Extract encryption details
        ciphertext = envelope.get('ciphertext')
        timestamp = envelope.get('timestamp')
        
        if not ciphertext or not timestamp:
            raise click.ClickException("Invalid envelope format")
        
        # Decrypt using Kaalka
        if KAALKA_AVAILABLE:
            plaintext = decrypt(ciphertext, time_key=timestamp)
        else:
            raise click.ClickException("Kaalka package not available")
        
        # Output decrypted text
        if output:
            with open(output, 'w') as f:
                f.write(plaintext)
            click.echo(f"✅ Decrypted text saved to: {output}")
        else:
            click.echo("📝 Decrypted Text:")
            click.echo(plaintext)
            
    except Exception as e:
        raise click.ClickException(f"Decryption failed: {e}")

@file.command()
@click.argument('file_path', type=click.Path(exists=True))
@click.option('--output', '-o', help='Output file path (.kaalka extension)')
@click.option('--time-key', help='Custom time key for encryption')
def encrypt_file(file_path: str, output: Optional[str], time_key: Optional[str]):
    """Encrypt file using Kaalka"""
    try:
        # Read file
        with open(file_path, 'rb') as f:
            file_data = f.read()
        
        # Generate output path
        if not output:
            output = f"{file_path}.kaalka"
        
        # Use custom time key or current time
        tk = time_key or datetime.utcnow().isoformat()
        
        # Encrypt file data
        if KAALKA_AVAILABLE:
            # Convert bytes to list for Kaalka
            data_list = list(file_data)
            encrypted = encrypt(data_list, time_key=tk)
        else:
            raise click.ClickException("Kaalka package not available")
        
        # Save encrypted file
        with open(output, 'w') as f:
            f.write(encrypted)
        
        click.echo(f"✅ File encrypted: {file_path} → {output}")
        click.echo(f"🔑 Time key: {tk}")
        
    except Exception as e:
        raise click.ClickException(f"File encryption failed: {e}")

@file.command()
@click.argument('encrypted_file', type=click.Path(exists=True))
@click.option('--output', '-o', help='Output file path')
@click.option('--time-key', required=True, help='Time key used for encryption')
def decrypt_file(encrypted_file: str, output: Optional[str], time_key: str):
    """Decrypt Kaalka encrypted file"""
    try:
        # Read encrypted file
        with open(encrypted_file, 'r') as f:
            encrypted_data = f.read()
        
        # Generate output path
        if not output:
            if encrypted_file.endswith('.kaalka'):
                output = encrypted_file[:-7]  # Remove .kaalka extension
            else:
                output = f"{encrypted_file}.decrypted"
        
        # Decrypt using Kaalka
        if KAALKA_AVAILABLE:
            decrypted = decrypt(encrypted_data, time_key=time_key)
            
            # Convert result to bytes
            if isinstance(decrypted, list):
                file_data = bytes(decrypted)
            elif isinstance(decrypted, str):
                file_data = decrypted.encode()
            else:
                file_data = bytes(decrypted)
        else:
            raise click.ClickException("Kaalka package not available")
        
        # Save decrypted file
        with open(output, 'wb') as f:
            f.write(file_data)
        
        click.echo(f"✅ File decrypted: {encrypted_file} → {output}")
        
    except Exception as e:
        raise click.ClickException(f"File decryption failed: {e}")

@vault.command()
@click.argument('user_id')
@click.argument('display_name')
@click.option('--output', '-o', default='kaalchat.vault', help='Vault output file')
@click.option('--password', prompt=True, hide_input=True, help='Vault password')
def create(user_id: str, display_name: str, output: str, password: str):
    """Create new KaalChat vault"""
    try:
        from datetime import datetime
        
        # Generate vault data
        timestamp = datetime.utcnow().isoformat()
        
        vault_data = {
            'version': '5.0.0',
            'identity': {
                'user_id': user_id,
                'display_name': display_name,
                'created_at': timestamp
            },
            'contacts': [],
            'metadata': {
                'created_at': timestamp,
                'kaalka_version': '5.0.0'
            }
        }
        
        # Encrypt vault with password-derived key
        if KAALKA_AVAILABLE:
            vault_json = json.dumps(vault_data)
            password_key = f"vault_{password}_{timestamp}"
            encrypted_vault = encrypt(vault_json, time_key=password_key)
            
            # Create final vault structure
            final_vault = {
                'kaalka_vault_version': '5.0.0',
                'encrypted_data': encrypted_vault,
                'timestamp': timestamp,
                'password_hint': len(password)
            }
        else:
            raise click.ClickException("Kaalka package not available")
        
        # Save vault
        with open(output, 'w') as f:
            json.dump(final_vault, f, indent=2)
        
        click.echo(f"✅ Vault created: {output}")
        click.echo(f"👤 User: {user_id} ({display_name})")
        click.echo(f"🔒 Encrypted with Kaalka v5.0.0")
        
    except Exception as e:
        raise click.ClickException(f"Vault creation failed: {e}")

@vault.command()
@click.argument('vault_file', type=click.Path(exists=True))
@click.option('--password', prompt=True, hide_input=True, help='Vault password')
def info(vault_file: str, password: str):
    """Display vault information"""
    try:
        # Load vault
        with open(vault_file, 'r') as f:
            vault = json.load(f)
        
        timestamp = vault.get('timestamp')
        if not timestamp:
            raise click.ClickException("Invalid vault format")
        
        # Decrypt vault
        if KAALKA_AVAILABLE:
            encrypted_data = vault.get('encrypted_data')
            password_key = f"vault_{password}_{timestamp}"
            decrypted_json = decrypt(encrypted_data, time_key=password_key)
            vault_data = json.loads(decrypted_json)
        else:
            raise click.ClickException("Kaalka package not available")
        
        # Display info
        identity = vault_data.get('identity', {})
        contacts = vault_data.get('contacts', [])
        
        click.echo("📋 Vault Information:")
        click.echo(f"Version: {vault_data.get('version', 'Unknown')}")
        click.echo(f"User ID: {identity.get('user_id', 'Unknown')}")
        click.echo(f"Display Name: {identity.get('display_name', 'Unknown')}")
        click.echo(f"Created: {identity.get('created_at', 'Unknown')}")
        click.echo(f"Contacts: {len(contacts)}")
        
        if contacts:
            click.echo("\n👥 Contacts:")
            for contact in contacts:
                click.echo(f"  • {contact.get('display_name', 'Unknown')} ({contact.get('contact_id', 'Unknown')})")
        
    except Exception as e:
        raise click.ClickException(f"Failed to read vault: {e}")

@cli.command()
@click.option('--host', default='localhost', help='Server host')
@click.option('--port', default=8000, help='Server port')
def test_server(host: str, port: int):
    """Test connection to KaalChat server"""
    try:
        import requests
        
        url = f"http://{host}:{port}/"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            click.echo("✅ Server connection successful!")
            click.echo(f"Service: {data.get('service', 'Unknown')}")
            click.echo(f"Version: {data.get('version', 'Unknown')}")
            click.echo(f"Encryption: {data.get('encryption', 'Unknown')}")
            click.echo(f"Status: {data.get('status', 'Unknown')}")
        else:
            click.echo(f"❌ Server returned status: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        click.echo(f"❌ Cannot connect to server at {host}:{port}")
    except Exception as e:
        click.echo(f"❌ Connection test failed: {e}")

@cli.command()
def version():
    """Show version information"""
    click.echo("KaalChat CLI v1.0.0")
    click.echo("Encryption: Kaalka v5.0.0 ONLY")
    click.echo("Security Constraint: NO external crypto libraries")
    
    if KAALKA_AVAILABLE:
        click.echo("✅ Kaalka package available")
    else:
        click.echo("❌ Kaalka package not found")

if __name__ == '__main__':
    cli()