// KAALKA ADAPTER UNIT TESTS
// KaalChat v1.0.0 - Test Kaalka adapter with roundtrip encryption

import 'package:flutter_test/flutter_test.dart';
import 'dart:typed_data';
import 'package:kaalchat/kaalka_adapter.dart';

void main() {
  group('KaalkaAdapter Tests', () {
    setUpAll(() async {
      await KaalkaAdapter.initialize();
    });

    test('should encrypt and decrypt text successfully', () async {
      const plaintext = 'Hello, Kaalka World!';
      const timeKey = '2024-01-15T10:30:00Z';

      // Encrypt
      final encrypted = await KaalkaAdapter.encryptText(
        plaintext: plaintext,
        timeKey: timeKey,
      );

      expect(encrypted, isNotEmpty);
      expect(encrypted, isNot(equals(plaintext)));

      // Decrypt
      final decrypted = await KaalkaAdapter.decryptText(
        ciphertext: encrypted,
        timeKey: timeKey,
      );

      expect(decrypted, equals(plaintext));
    });

    test('should encrypt and decrypt binary data successfully', () async {
      final data = List.generate(256, (i) => i % 256);
      final dataBytes = Uint8List.fromList(data);
      const timeKey = '2024-01-15T10:30:00Z';

      // Encrypt
      final encrypted = await KaalkaAdapter.encryptData(
        data: dataBytes,
        timeKey: timeKey,
      );

      expect(encrypted, isNotEmpty);

      // Decrypt
      final decrypted = await KaalkaAdapter.decryptData(
        ciphertext: encrypted,
        timeKey: timeKey,
      );

      expect(decrypted, equals(dataBytes));
    });

    test('should create and validate envelope successfully', () async {
      const plaintext = 'Secret message';
      const senderId = 'alice_2024';
      const receiverId = 'bob_crypto';

      // Encrypt envelope
      final envelope = await KaalkaAdapter.encryptEnvelope(
        plaintext: plaintext,
        senderId: senderId,
        receiverId: receiverId,
      );

      expect(envelope, isA<Map<String, dynamic>>());
      expect(envelope['senderId'], equals(senderId));
      expect(envelope['receiverId'], equals(receiverId));
      expect(envelope, containsPair('ciphertext', isA<String>()));
      expect(envelope, containsPair('seal', isA<String>()));
      expect(envelope, containsPair('timestamp', isA<String>()));

      // Validate envelope structure
      expect(KaalkaAdapter.isValidEnvelope(envelope), isTrue);

      // Decrypt envelope
      final decrypted = await KaalkaAdapter.decryptEnvelope(
        envelope: envelope,
        receiverId: receiverId,
      );

      expect(decrypted, equals(plaintext));
    });

    test('should encrypt and decrypt file chunks successfully', () async {
      final fileData = Uint8List.fromList(
        List.generate(2048, (i) => (i * 13) % 256)
      );
      const senderId = 'file_sender';
      const receiverId = 'file_receiver';

      // Encrypt file chunks
      final chunks = await KaalkaAdapter.encryptFileChunks(
        fileBytes: fileData,
        senderId: senderId,
        receiverId: receiverId,
      );

      expect(chunks, isNotEmpty);
      expect(chunks, isA<List<Map<String, dynamic>>>());

      // Decrypt file chunks
      final decryptedData = await KaalkaAdapter.decryptFileChunks(
        encryptedChunks: chunks,
        receiverId: receiverId,
      );

      expect(decryptedData, equals(fileData));
    });

    test('should validate timestamp correctly', () {
      final now = DateTime.now().toUtc().toIso8601String();
      final pastTime = DateTime.now()
          .subtract(const Duration(minutes: 10))
          .toUtc()
          .toIso8601String();
      final futureTime = DateTime.now()
          .add(const Duration(minutes: 10))
          .toUtc()
          .toIso8601String();

      // Current time should be valid
      expect(KaalkaAdapter.isTimestampValid(now), isTrue);

      // Past time beyond window should be invalid
      expect(KaalkaAdapter.isTimestampValid(pastTime), isFalse);

      // Future time beyond window should be invalid
      expect(KaalkaAdapter.isTimestampValid(futureTime), isFalse);

      // Invalid format should be invalid
      expect(KaalkaAdapter.isTimestampValid('invalid-timestamp'), isFalse);
    });

    test('should generate consistent safety numbers', () {
      const ownId = 'alice_2024';
      const contactId = 'bob_crypto';

      final safetyNumber1 = KaalkaAdapter.generateSafetyNumber(
        ownIdentifier: ownId,
        contactIdentifier: contactId,
      );

      final safetyNumber2 = KaalkaAdapter.generateSafetyNumber(
        ownIdentifier: ownId,
        contactIdentifier: contactId,
      );

      // Same inputs should produce same safety number
      expect(safetyNumber1, equals(safetyNumber2));

      // Should be properly formatted
      expect(safetyNumber1, matches(r'^\d{3} \d{3} \d{3} \d{3}$'));

      // Different order should produce same result (commutative)
      final safetyNumber3 = KaalkaAdapter.generateSafetyNumber(
        ownIdentifier: contactId,
        contactIdentifier: ownId,
      );

      expect(safetyNumber1, equals(safetyNumber3));
    });

    test('should fail with wrong time key', () async {
      const plaintext = 'Test message';
      const correctTimeKey = '2024-01-15T10:30:00Z';
      const wrongTimeKey = '2024-01-15T10:31:00Z';

      // Encrypt with correct key
      final encrypted = await KaalkaAdapter.encryptText(
        plaintext: plaintext,
        timeKey: correctTimeKey,
      );

      // Decrypt with wrong key should fail or return garbage
      expect(() async {
        await KaalkaAdapter.decryptText(
          ciphertext: encrypted,
          timeKey: wrongTimeKey,
        );
      }, throwsA(isA<KaalkaAdapterException>()));
    });

    test('should reject invalid envelope structure', () {
      final invalidEnvelopes = [
        // Missing required fields
        {'senderId': 'alice'},
        
        // Invalid timestamp
        {
          'senderId': 'alice',
          'receiverId': 'bob',
          'timestamp': 'invalid-timestamp',
          'window': 5,
          'seq': 1,
          'ciphertext': 'data',
          'seal': 'seal'
        },
        
        // Invalid sequence number
        {
          'senderId': 'alice',
          'receiverId': 'bob',
          'timestamp': '2024-01-15T10:30:00Z',
          'window': 5,
          'seq': -1,
          'ciphertext': 'data',
          'seal': 'seal'
        },
      ];

      for (final envelope in invalidEnvelopes) {
        expect(KaalkaAdapter.isValidEnvelope(envelope), isFalse);
      }
    });

    test('should handle encryption/decryption exceptions', () async {
      // Test with empty data
      expect(() async {
        await KaalkaAdapter.encryptText(plaintext: '', timeKey: 'test');
      }, throwsA(isA<KaalkaAdapterException>()));

      // Test with null/invalid ciphertext
      expect(() async {
        await KaalkaAdapter.decryptText(ciphertext: '', timeKey: 'test');
      }, throwsA(isA<KaalkaAdapterException>()));
    });
  });

  group('Cross-language Compatibility Tests', () {
    test('should produce compatible envelopes for server validation', () async {
      const plaintext = 'Cross-language test message';
      const senderId = 'dart_client';
      const receiverId = 'python_server';
      const timestamp = '2024-01-15T10:30:00.000Z';

      final envelope = await KaalkaAdapter.encryptEnvelope(
        plaintext: plaintext,
        senderId: senderId,
        receiverId: receiverId,
        timestamp: timestamp,
      );

      // Envelope should have server-compatible structure
      expect(envelope, containsPair('senderId', senderId));
      expect(envelope, containsPair('receiverId', receiverId));
      expect(envelope, containsPair('timestamp', isA<String>()));
      expect(envelope, containsPair('window', isA<int>()));
      expect(envelope, containsPair('seq', isA<int>()));
      expect(envelope, containsPair('ciphertext', isA<String>()));
      expect(envelope, containsPair('seal', isA<String>()));

      // Validate structure for server compatibility
      expect(KaalkaAdapter.isValidEnvelope(envelope), isTrue);
    });
  });
}