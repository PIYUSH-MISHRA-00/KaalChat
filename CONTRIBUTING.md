# 🇮🇳 Contributing to KaalChat 🔐

<div align="center">

**India's First Messaging App with Indigenous Kaalka Encryption**

*Help us build the world's most secure messaging platform*

[![Made in India](https://img.shields.io/badge/Made%20in-India-FF8C00?style=for-the-badge&logo=india)](https://en.wikipedia.org/wiki/India)
[![Kaalka v5.0.0](https://img.shields.io/badge/Kaalka-v5.0.0-00FF00?style=for-the-badge)](https://kaalka.org)
[![Contributors Welcome](https://img.shields.io/badge/Contributors-Welcome-4CAF50?style=for-the-badge)](https://github.com/yourusername/kaalchat)

</div>

---

## 🌟 **Welcome Contributors!**

Thank you for your interest in contributing to **KaalChat** - India's revolutionary secure messaging platform with indigenous Kaalka v5.0.0 encryption! Your contributions help advance **cryptographic sovereignty** and secure communications.

---

## 📋 **Table of Contents**

- [🎯 Project Vision](#-project-vision)
- [🔐 Security First Principles](#-security-first-principles)
- [🤝 How to Contribute](#-how-to-contribute)
- [🚀 Getting Started](#-getting-started)
- [💻 Development Workflow](#-development-workflow)
- [🧪 Testing Guidelines](#-testing-guidelines)
- [📝 Code Standards](#-code-standards)
- [🔒 Security Guidelines](#-security-guidelines)
- [📚 Documentation](#-documentation)
- [🐛 Bug Reports](#-bug-reports)
- [✨ Feature Requests](#-feature-requests)
- [💬 Community Guidelines](#-community-guidelines)
- [⚖️ Legal Information](#️-legal-information)

---

## 🎯 **Project Vision**

KaalChat aims to achieve **complete cryptographic sovereignty** for India by:

- 🇮🇳 **Indigenous Encryption**: Exclusive use of Kaalka v5.0.0 algorithm
- 🔐 **Zero External Dependencies**: No RSA/AES/SHA/HMAC/JWT/libsodium
- 🌍 **Cross-Platform Security**: Consistent protection across all devices
- 🛡️ **Zero-Knowledge Architecture**: Server never decrypts messages
- ⏱️ **Time-First Protocol**: Advanced replay attack protection

---

## 🔐 **Security First Principles**

### ⚠️ **CRITICAL SECURITY CONSTRAINTS**

Before contributing, understand these **non-negotiable** security requirements:

| **Requirement** | **Description** | **Enforcement** |
|----------------|----------------|-----------------|
| 🔒 **Kaalka ONLY** | Only Kaalka v5.0.0 for ALL crypto operations | **MANDATORY** |
| ❌ **No External Crypto** | Zero RSA/AES/SHA/HMAC/JWT/libsodium | **FORBIDDEN** |
| 🕒 **Time-Based Security** | All operations must include timestamps | **REQUIRED** |
| 🚫 **Zero-Knowledge Server** | Server NEVER decrypts client messages | **ENFORCED** |
| 🔄 **Replay Protection** | 5-minute window validation for all messages | **MANDATORY** |

### 🛡️ **Security Review Process**

All contributions undergo **mandatory security review**:

1. **Code Security Scan** - Automated checking for forbidden libraries
2. **Cryptographic Audit** - Manual review of all encryption operations
3. **Time Protocol Validation** - Verification of timestamp handling
4. **Zero-Knowledge Compliance** - Server architecture validation

---

## 🤝 **How to Contribute**

### 🎯 **Types of Contributions Welcome**

| **Contribution Type** | **Description** | **Requirements** |
|----------------------|----------------|------------------|
| 🐛 **Bug Fixes** | Fix security vulnerabilities, performance issues | Security compliance |
| ✨ **Features** | New functionality following security constraints | Kaalka-only implementation |
| 📚 **Documentation** | Improve guides, API docs, security documentation | Technical accuracy |
| 🧪 **Testing** | Unit tests, integration tests, security tests | Comprehensive coverage |
| 🎨 **UI/UX** | User interface improvements, accessibility | No security impact |
| 🌍 **Localization** | Translation and internationalization | Text-only changes |

### 🚫 **NOT Accepted**

- ❌ Code using external cryptographic libraries
- ❌ Changes that compromise zero-knowledge architecture
- ❌ Modifications that weaken time-based security
- ❌ Any reduction in security guarantees
- ❌ Commercial or proprietary integrations

---

## 🚀 **Getting Started**

### 🔧 **Prerequisites**

Ensure you have the required development environment:

```bash
# Required Software
- Flutter SDK 3.32.5+
- Dart SDK 3.8.1+
- Python 3.11+
- Git
- Docker (optional)

# Required Packages
- Kaalka v5.0.0 (MANDATORY)
```

### 📥 **Fork and Clone**

```bash
# 1. Fork the repository on GitHub
# 2. Clone your fork
git clone https://github.com/YOUR_USERNAME/kaalchat.git
cd kaalchat

# 3. Add upstream remote
git remote add upstream https://github.com/ORIGINAL_OWNER/kaalchat.git

# 4. Create development branch
git checkout -b feature/your-feature-name
```

### 🛠️ **Setup Development Environment**

```bash
# Flutter App Setup
cd app
flutter pub get
flutter analyze  # Must pass with no issues

# FastAPI Server Setup
cd ../server/fastapi_kaalchat
pip install -r requirements.txt
python -m uvicorn app.simple_main:app --reload

# CLI Tools Setup
cd ../../cli
pip install kaalka>=5.0.0
python kaalchat_cli.py --help
```

### ✅ **Verify Setup**

```bash
# Run all tests
flutter test                    # Flutter tests
python -m pytest              # Python tests
python tests/integration/test_end_to_end.py  # Integration tests

# Security validation
flutter analyze                # Must show "No issues found!"
python kaalchat_cli.py test-server --url http://localhost:8000
```

---

## 💻 **Development Workflow**

### 🔄 **Standard Workflow**

1. **📋 Create Issue** - Describe the bug/feature/improvement
2. **🌿 Create Branch** - `git checkout -b feature/issue-number`
3. **💻 Develop** - Write code following security guidelines
4. **🧪 Test** - Comprehensive testing including security tests
5. **📝 Document** - Update documentation and comments
6. **🔍 Review** - Self-review for security compliance
7. **📤 Submit PR** - Create pull request with detailed description
8. **🔒 Security Review** - Await mandatory security approval
9. **✅ Merge** - After all checks pass

### 🌿 **Branch Naming Convention**

```bash
# Features
feature/dual-layer-storage-enhancement
feature/cross-platform-ui-improvement

# Bug fixes
bugfix/envelope-validation-issue
bugfix/timestamp-window-bug

# Documentation
docs/api-reference-update
docs/security-architecture-guide

# Testing
test/integration-coverage-improvement
test/security-compliance-validation
```

### 📝 **Commit Message Format**

```bash
# Format: type(scope): description

# Examples:
feat(security): implement dual-layer Kaalka storage encryption
fix(server): resolve envelope validation timestamp issue
docs(readme): update deployment instructions
test(integration): add cross-platform security validation
refactor(adapter): optimize Kaalka encryption performance
```

---

## 🧪 **Testing Guidelines**

### 🎯 **Testing Requirements**

All contributions MUST include appropriate tests:

| **Test Type** | **Required For** | **Coverage** |
|--------------|------------------|--------------|
| **Unit Tests** | All new functions/classes | 100% |
| **Integration Tests** | API endpoints, services | 100% |
| **Security Tests** | Crypto operations | **MANDATORY** |
| **Cross-Platform Tests** | Flutter components | All platforms |
| **Performance Tests** | Critical paths | <500ms latency |

### 🔒 **Security Testing Requirements**

```bash
# Security test categories (ALL REQUIRED)
1. Cryptographic Validation Tests
2. Time Window Compliance Tests  
3. Zero-Knowledge Architecture Tests
4. Replay Attack Prevention Tests
5. Cross-Platform Security Consistency Tests
```

### 🏃 **Running Tests**

```bash
# Flutter Tests
cd app
flutter test --coverage
flutter test integration_test/

# Python Tests
cd server/fastapi_kaalchat
python -m pytest tests/ -v --cov=app
python -m pytest tests/test_security.py

# Security Compliance Tests
python tests/security_validation.py
dart test/security_compliance_test.dart

# End-to-End Tests
python tests/integration/test_end_to_end.py
```

---

## 📝 **Code Standards**

### 🎨 **Dart/Flutter Standards**

```dart
// File header (REQUIRED for security-critical files)
// KAALKA SECURITY MODULE - CRITICAL COMPONENT
// KaalChat v1.0.0 - All crypto operations MUST use only Kaalka v5.0.0
// NO external crypto libraries permitted

// Class documentation
/// Secure key store for Kaalka Sundial secrets
/// 
/// Provides secure storage using ONLY Kaalka v5.0.0 encryption
/// SECURITY CONSTRAINT: No external crypto libraries allowed
class SecureKeyStore {
  // Implementation...
}

// Function documentation
/// Encrypts data using pure Kaalka v5.0.0 algorithm
/// 
/// [plaintext]: Data to encrypt
/// [timeKey]: Optional time-based key (uses current time if null)
/// Returns: Encrypted string using Kaalka algorithm
/// 
/// SECURITY: This function ONLY uses Kaalka v5.0.0 encryption
static Future<String> encryptWithKaalka({
  required String plaintext,
  String? timeKey,
}) async {
  // Implementation...
}
```

### 🐍 **Python Standards**

```python
"""
KAALKA ADAPTER - SECURITY CRITICAL MODULE
KaalChat v1.0.0 - Exclusive Kaalka v5.0.0 integration
SECURITY CONSTRAINT: NO external crypto libraries allowed
"""

import kaalka  # ONLY allowed crypto import

class KaalkaAdapter:
    """
    Kaalka v5.0.0 exclusive cryptographic operations
    
    This adapter implements all required cryptographic operations
    using ONLY the Kaalka package. No external crypto libraries
    are permitted.
    
    Security Constraints:
        - Only Kaalka v5.0.0 encryption
        - Time-based key validation
        - Zero-knowledge server compliance
    """
    
    @staticmethod
    async def encrypt_envelope(plaintext: str, sender_id: str, 
                             receiver_id: str) -> dict:
        """
        Encrypt envelope using Kaalka v5.0.0 Protocol
        
        Args:
            plaintext: Message content to encrypt
            sender_id: Sender identifier
            receiver_id: Receiver identifier
            
        Returns:
            Encrypted envelope dict
            
        Security:
            Uses ONLY Kaalka v5.0.0 Protocol API
            Includes timestamp validation for replay protection
        """
        # Implementation using ONLY Kaalka
```

### 🔒 **Security Code Standards**

```dart
// MANDATORY security headers for crypto files
// ⚠️ SECURITY CRITICAL: This file handles encryption operations
// ✅ KAALKA ONLY: Uses exclusively Kaalka v5.0.0 encryption
// ❌ NO EXTERNAL CRYPTO: No RSA/AES/SHA/HMAC/JWT allowed

class KaalkaSecurityModule {
  // ALWAYS use try-catch for crypto operations
  static Future<String> secureOperation() async {
    try {
      // ONLY Kaalka operations allowed
      final result = await KaalkaAdapter.encrypt(/* params */);
      return result;
    } catch (e) {
      // Security-aware error handling
      throw SecurityException('Kaalka operation failed: $e');
    }
  }
  
  // ALWAYS validate timestamps
  static bool isTimestampValid(String timestamp) {
    try {
      final messageTime = DateTime.parse(timestamp);
      final now = DateTime.now().toUtc();
      final difference = now.difference(messageTime).abs();
      return difference.inMinutes <= 5; // 5-minute window
    } catch (e) {
      return false; // Fail secure
    }
  }
}
```

---

## 🔒 **Security Guidelines**

### ⚠️ **CRITICAL: Security Review Checklist**

Before submitting any contribution, verify:

- [ ] **Kaalka ONLY**: No external crypto libraries used
- [ ] **Time Validation**: All operations include timestamp checks  
- [ ] **Zero-Knowledge**: Server never decrypts client data
- [ ] **Replay Protection**: 5-minute window validation implemented
- [ ] **Error Handling**: Fail-secure error handling for crypto operations
- [ ] **Input Validation**: All inputs properly validated
- [ ] **Memory Safety**: No sensitive data left in memory
- [ ] **Cross-Platform**: Consistent security across all platforms

### 🛡️ **Security Code Patterns**

#### ✅ **CORRECT: Kaalka-Only Implementation**

```dart
// CORRECT: Using only Kaalka v5.0.0
final encrypted = await KaalkaAdapter.encryptText(
  plaintext: message,
  timeKey: currentTimestamp,
);
```

#### ❌ **FORBIDDEN: External Crypto**

```dart
// FORBIDDEN: Using external crypto libraries
import 'dart:crypto';  // ❌ NOT ALLOWED
import 'package:crypto/crypto.dart';  // ❌ NOT ALLOWED

final hash = sha256.convert(utf8.encode(data));  // ❌ FORBIDDEN
```

#### ✅ **CORRECT: Time-Based Security**

```dart
// CORRECT: Including timestamp validation
if (!KaalkaAdapter.isTimestampValid(envelope['timestamp'])) {
  throw SecurityException('Invalid timestamp - possible replay attack');
}
```

### 🔐 **Cryptographic Best Practices**

1. **Always use Kaalka v5.0.0** for ALL cryptographic operations
2. **Validate timestamps** on every encrypted message
3. **Implement fail-secure** error handling
4. **Clear sensitive data** from memory after use
5. **Use secure random** generation from Kaalka only
6. **Validate all inputs** before cryptographic operations
7. **Log security events** without exposing sensitive data

---

## 📚 **Documentation**

### 📖 **Documentation Requirements**

All contributions must include:

- **Code Comments**: Detailed inline documentation
- **API Documentation**: For all public methods
- **Security Notes**: For crypto-related functions
- **Examples**: Usage examples for new features
- **Tests**: Test documentation and coverage

### 📝 **Documentation Standards**

```dart
/// Encrypts user data using indigenous Kaalka v5.0.0 encryption
/// 
/// This function provides secure encryption for user data storage
/// using exclusively Kaalka v5.0.0 algorithm. No external crypto
/// libraries are used to maintain security independence.
/// 
/// **Security Constraints:**
/// - ONLY Kaalka v5.0.0 encryption algorithm
/// - Time-based key derivation for replay protection
/// - Cross-platform security consistency
/// 
/// **Usage Example:**
/// ```dart
/// final encrypted = await encryptUserData(
///   userData: 'sensitive information',
///   userId: 'user123',
/// );
/// ```
/// 
/// **Parameters:**
/// - [userData]: The plaintext data to encrypt
/// - [userId]: User identifier for key derivation
/// 
/// **Returns:**
/// Encrypted string using Kaalka v5.0.0 algorithm
/// 
/// **Throws:**
/// - [SecurityException]: If encryption fails
/// - [ValidationException]: If inputs are invalid
/// 
/// **See Also:**
/// - [decryptUserData] for decryption operations
/// - [KaalkaAdapter] for low-level crypto operations
static Future<String> encryptUserData({
  required String userData,
  required String userId,
}) async {
  // Implementation...
}
```

---

## 🐛 **Bug Reports**

### 📋 **Bug Report Template**

When reporting bugs, use this template:

```markdown
## 🐛 Bug Report

### 📝 Description
Brief description of the bug.

### 🔒 Security Impact
- [ ] No security impact
- [ ] Potential security vulnerability
- [ ] Critical security issue

### 🔄 Steps to Reproduce
1. Step 1
2. Step 2
3. Step 3

### 💻 Environment
- OS: [Windows/macOS/Linux]
- Flutter Version: [version]
- Python Version: [version]
- Kaalka Version: [version]

### 📊 Expected Behavior
What should happen.

### ❌ Actual Behavior
What actually happens.

### 📸 Screenshots/Logs
If applicable, add screenshots or log files.

### 🔒 Security Considerations
Any security implications of this bug.
```

### 🚨 **Security Vulnerability Reporting**

For security vulnerabilities:

1. **DO NOT** create public issues
2. **Email directly**: security@kaalchat.com
3. **Include**: Detailed description and impact assessment
4. **Wait for**: Acknowledgment before public disclosure

---

## ✨ **Feature Requests**

### 📋 **Feature Request Template**

```markdown
## ✨ Feature Request

### 📝 Description
Brief description of the feature.

### 🎯 Use Case
Why is this feature needed?

### 🔒 Security Compliance
- [ ] Uses only Kaalka v5.0.0 encryption
- [ ] Maintains zero-knowledge architecture
- [ ] Includes time-based validation
- [ ] No external crypto dependencies

### 💻 Proposed Implementation
High-level implementation approach.

### 🧪 Testing Strategy
How will this feature be tested?

### 📚 Documentation Impact
What documentation needs to be updated?
```

---

## 💬 **Community Guidelines**

### 🤝 **Code of Conduct**

We are committed to providing a welcoming and inclusive environment:

- ✅ **Be respectful** and professional in all interactions
- ✅ **Focus on constructive** feedback and discussions
- ✅ **Help others** learn and improve their contributions
- ✅ **Respect diverse** perspectives and experiences
- ❌ **No harassment**, discrimination, or offensive behavior
- ❌ **No spam** or off-topic discussions
- ❌ **No sharing** of sensitive security information publicly

### 🌍 **Communication Channels**

- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: General questions and ideas
- **Security Email**: security@kaalchat.com (vulnerabilities only)
- **Documentation**: Wiki and README files

---

## ⚖️ **Legal Information**

### 📄 **Contribution License**

By contributing to KaalChat, you agree that:

1. **Ownership**: All contributions become property of the project owner
2. **License Compliance**: Contributions must comply with project license
3. **No Commercial Use**: Contributors cannot sell or distribute the application
4. **Modification Rights**: Contributors can modify for personal/educational use
5. **Security Obligations**: Contributors must follow security guidelines
6. **Warranty Disclaimer**: Contributions provided "as-is" without warranty

### 🔒 **Security Obligations**

Contributors are responsible for:

- Following security guidelines and constraints
- Not introducing security vulnerabilities
- Maintaining cryptographic compliance (Kaalka-only)
- Properly handling sensitive information
- Reporting security issues responsibly

### 📋 **Contribution Agreement**

Before your first contribution, you must:

1. Read and understand the security guidelines
2. Agree to the contribution terms
3. Verify your development environment setup
4. Pass the security compliance checklist

---

## 🙏 **Recognition**

### 🌟 **Contributor Hall of Fame**

Outstanding contributors will be recognized for:

- **Security Enhancements**: Improving cryptographic security
- **Feature Development**: Adding valuable functionality  
- **Documentation**: Improving guides and documentation
- **Testing**: Enhancing test coverage and quality
- **Bug Fixes**: Resolving critical issues

### 🏆 **Contribution Levels**

| **Level** | **Requirements** | **Recognition** |
|-----------|------------------|------------------|
| 🥉 **Contributor** | 1+ merged PR | GitHub profile mention |
| 🥈 **Active Contributor** | 5+ merged PRs | README acknowledgment |
| 🥇 **Core Contributor** | 20+ merged PRs | Special recognition |
| 🏆 **Security Champion** | Security-focused contributions | Hall of Fame |

---

## 📞 **Support**

### 🆘 **Getting Help**

If you need assistance:

1. **Check Documentation**: README, API docs, security guides
2. **Search Issues**: Existing issues and discussions
3. **Ask Questions**: GitHub Discussions for general questions
4. **Report Bugs**: GitHub Issues for specific problems

### 📧 **Contact Information**

- **General Questions**: GitHub Discussions
- **Bug Reports**: GitHub Issues
- **Security Issues**: security@kaalchat.com
- **Feature Requests**: GitHub Issues with feature template

---

<div align="center">

## 🇮🇳 **Join the Revolution!** 🔐

*Help us build India's first completely sovereign secure messaging platform!*

**Together, we're creating the future of secure communications** 🚀

[![Start Contributing](https://img.shields.io/badge/Start-Contributing-4CAF50?style=for-the-badge&logo=github)](https://github.com/yourusername/kaalchat/issues)
[![Security First](https://img.shields.io/badge/Security-First-FF0000?style=for-the-badge&logo=shield)](https://kaalka.org)
[![Made in India](https://img.shields.io/badge/Made%20in-India-FF8C00?style=for-the-badge&logo=india)](https://digital.india.gov.in)

---

**Thank you for contributing to India's cryptographic sovereignty!** 🇮🇳

</div>