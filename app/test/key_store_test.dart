// KEY STORE UNIT TESTS
// KaalChat v1.0.0 - Test secure key storage and vault operations

import 'package:flutter_test/flutter_test.dart';
import 'package:kaalchat/services/key_store.dart';
import 'dart:typed_data';

void main() {
  group('KeyStore Tests', () {
    late KeyStore keyStore;

    setUp(() async {
      keyStore = KeyStore();
      await keyStore.initialize();
    });

    tearDown(() async {
      // Clean up test data
      try {
        await keyStore.clearAllData();
      } catch (e) {
        // Ignore cleanup errors in tests
      }
    });

    test('should initialize successfully', () async {
      expect(keyStore, isNotNull);
      
      // Should be able to check for existing identity
      final hasIdentity = await keyStore.hasOwnSundial();
      expect(hasIdentity, isA<bool>());
    });

    test('should generate and store own identity', () async {
      const userId = 'test_user_2024';
      const displayName = 'Test User';

      // Generate identity
      final identity = await keyStore.generateOwnSundial(
        userId: userId,
        displayName: displayName,
      );

      expect(identity, isNotNull);
      expect(identity.userId, contains(userId));
      expect(identity.displayName, equals(displayName));
      expect(identity.publicKey, isNotEmpty);
      expect(identity.privateKey, isNotEmpty);
      expect(identity.createdAt, isNotEmpty);

      // Should now have own identity
      final hasIdentity = await keyStore.hasOwnSundial();
      expect(hasIdentity, isTrue);

      // Should be able to retrieve identity
      final retrievedIdentity = await keyStore.getOwnIdentity();
      expect(retrievedIdentity, isNotNull);
      expect(retrievedIdentity!.userId, equals(identity.userId));
      expect(retrievedIdentity.displayName, equals(identity.displayName));
    });

    test('should not allow duplicate identity creation', () async {
      const userId = 'duplicate_test';

      // Create first identity
      await keyStore.generateOwnSundial(userId: userId);

      // Attempt to create another should fail
      expect(() async {
        await keyStore.generateOwnSundial(userId: 'another_user');
      }, throwsA(isA<KeyStoreException>()));
    });

    test('should store and retrieve contacts', () async {
      const contactId = 'alice_2024';
      const displayName = 'Alice Johnson';
      final publicKey = Uint8List.fromList(List.generate(32, (i) => i));

      // Store contact
      await keyStore.storeContact(
        contactId: contactId,
        displayName: displayName,
        publicKey: publicKey,
      );

      // Retrieve contact
      final contact = await keyStore.getContact(contactId);
      expect(contact, isNotNull);
      expect(contact!.contactId, equals(contactId));
      expect(contact.displayName, equals(displayName));
      expect(contact.publicKey, equals(publicKey));
      expect(contact.addedAt, isNotEmpty);

      // Get all contacts
      final allContacts = await keyStore.getAllContacts();
      expect(allContacts, hasLength(1));
      expect(allContacts.first.contactId, equals(contactId));
    });

    test('should handle multiple contacts', () async {
      final contacts = [
        ('alice_2024', 'Alice Johnson'),
        ('bob_crypto', 'Bob Wilson'),
        ('carol_secure', 'Carol Davis'),
      ];

      // Store multiple contacts
      for (final (id, name) in contacts) {
        await keyStore.storeContact(
          contactId: id,
          displayName: name,
          publicKey: Uint8List.fromList(List.generate(32, (i) => i + id.hashCode)),
        );
      }

      // Retrieve all contacts
      final allContacts = await keyStore.getAllContacts();
      expect(allContacts, hasLength(contacts.length));

      // Verify each contact
      for (final (id, name) in contacts) {
        final contact = await keyStore.getContact(id);
        expect(contact, isNotNull);
        expect(contact!.contactId, equals(id));
        expect(contact.displayName, equals(name));
      }
    });

    test('should export and import vault', () async {
      const userId = 'vault_test_user';
      const displayName = 'Vault Test User';
      const password = 'secure_vault_password_2024';

      // Create identity
      await keyStore.generateOwnSundial(
        userId: userId,
        displayName: displayName,
      );

      // Add some contacts
      await keyStore.storeContact(
        contactId: 'contact1',
        displayName: 'Contact One',
        publicKey: Uint8List.fromList(List.generate(32, (i) => i)),
      );

      await keyStore.storeContact(
        contactId: 'contact2',
        displayName: 'Contact Two',
        publicKey: Uint8List.fromList(List.generate(32, (i) => i + 100)),
      );

      // Export vault
      final vaultData = await keyStore.exportVault(password: password);
      expect(vaultData, isNotEmpty);
      expect(vaultData, contains('kaalka_vault_version'));

      // Clear all data
      await keyStore.clearAllData();
      expect(await keyStore.hasOwnSundial(), isFalse);
      expect(await keyStore.getAllContacts(), isEmpty);

      // Import vault
      await keyStore.importVault(
        vaultData: vaultData,
        password: password,
        overwriteExisting: true,
      );

      // Verify restored data
      expect(await keyStore.hasOwnSundial(), isTrue);
      
      final restoredIdentity = await keyStore.getOwnIdentity();
      expect(restoredIdentity, isNotNull);
      expect(restoredIdentity!.userId, contains(userId));
      expect(restoredIdentity.displayName, equals(displayName));

      final restoredContacts = await keyStore.getAllContacts();
      expect(restoredContacts, hasLength(2));
    });

    test('should fail vault import with wrong password', () async {
      const password = 'correct_password';
      const wrongPassword = 'wrong_password';

      // Create identity and export vault
      await keyStore.generateOwnSundial(userId: 'test_user');
      final vaultData = await keyStore.exportVault(password: password);

      // Clear data
      await keyStore.clearAllData();

      // Import with wrong password should fail
      expect(() async {
        await keyStore.importVault(
          vaultData: vaultData,
          password: wrongPassword,
        );
      }, throwsA(isA<KeyStoreException>()));
    });

    test('should generate safety numbers', () async {
      // Create own identity
      await keyStore.generateOwnSundial(userId: 'own_user');

      // Add contact
      await keyStore.storeContact(
        contactId: 'contact_user',
        displayName: 'Contact User',
        publicKey: Uint8List.fromList(List.generate(32, (i) => i)),
      );

      // Generate safety number
      final safetyNumber = await keyStore.generateSafetyNumber('contact_user');
      expect(safetyNumber, isNotEmpty);
      expect(safetyNumber, matches(r'^\d{3} \d{3} \d{3} \d{3}$'));

      // Same inputs should produce same result
      final safetyNumber2 = await keyStore.generateSafetyNumber('contact_user');
      expect(safetyNumber, equals(safetyNumber2));
    });

    test('should handle backup and restore operations', () async {
      const password = 'backup_test_password';

      // Create test data
      await keyStore.generateOwnSundial(userId: 'backup_user');
      await keyStore.storeContact(
        contactId: 'backup_contact',
        displayName: 'Backup Contact',
        publicKey: Uint8List.fromList(List.generate(32, (i) => i)),
      );

      // Create backup file
      final backupPath = await keyStore.backupToFile(password: password);
      expect(backupPath, isNotEmpty);

      // Clear data
      await keyStore.clearAllData();
      expect(await keyStore.hasOwnSundial(), isFalse);

      // Restore from backup
      await keyStore.restoreFromFile(
        filePath: backupPath,
        password: password,
        overwriteExisting: true,
      );

      // Verify restored data
      expect(await keyStore.hasOwnSundial(), isTrue);
      final contacts = await keyStore.getAllContacts();
      expect(contacts, hasLength(1));
      expect(contacts.first.contactId, equals('backup_contact'));
    });

    test('should handle errors gracefully', () async {
      // Test getting non-existent contact
      final nonExistentContact = await keyStore.getContact('non_existent');
      expect(nonExistentContact, isNull);

      // Test generating safety number without identity
      expect(() async {
        await keyStore.generateSafetyNumber('some_contact');
      }, throwsA(isA<KeyStoreException>()));

      // Test invalid vault data
      expect(() async {
        await keyStore.importVault(
          vaultData: 'invalid_vault_data',
          password: 'password',
        );
      }, throwsA(isA<KeyStoreException>()));
    });
  });

  group('KaalchatIdentity Tests', () {
    test('should serialize and deserialize correctly', () {
      final identity = KaalchatIdentity(
        userId: 'test_user',
        displayName: 'Test User',
        publicKey: Uint8List.fromList([1, 2, 3, 4]),
        privateKey: Uint8List.fromList([5, 6, 7, 8]),
        createdAt: '2024-01-15T10:30:00Z',
      );

      // Test JSON serialization
      final json = identity.toJson();
      expect(json['userId'], equals('test_user'));
      expect(json['displayName'], equals('Test User'));
      expect(json['createdAt'], equals('2024-01-15T10:30:00Z'));

      // Test metadata JSON
      final metadataJson = identity.toMetadataJson();
      expect(metadataJson, isNot(contains('privateKey')));
      expect(metadataJson['userId'], equals('test_user'));

      // Test deserialization
      final restoredIdentity = KaalchatIdentity.fromJson(json);
      expect(restoredIdentity.userId, equals(identity.userId));
      expect(restoredIdentity.displayName, equals(identity.displayName));
      expect(restoredIdentity.publicKey, equals(identity.publicKey));
      expect(restoredIdentity.privateKey, equals(identity.privateKey));
    });
  });

  group('KaalchatContact Tests', () {
    test('should serialize and deserialize correctly', () {
      final contact = KaalchatContact(
        contactId: 'test_contact',
        displayName: 'Test Contact',
        publicKey: Uint8List.fromList([9, 10, 11, 12]),
        metadata: {'verified': true},
        addedAt: '2024-01-15T10:30:00Z',
      );

      // Test JSON serialization
      final json = contact.toJson();
      expect(json['contactId'], equals('test_contact'));
      expect(json['displayName'], equals('Test Contact'));
      expect(json['metadata']['verified'], isTrue);

      // Test deserialization
      final restoredContact = KaalchatContact.fromJson(json);
      expect(restoredContact.contactId, equals(contact.contactId));
      expect(restoredContact.displayName, equals(contact.displayName));
      expect(restoredContact.publicKey, equals(contact.publicKey));
      expect(restoredContact.metadata, equals(contact.metadata));
    });
  });
}