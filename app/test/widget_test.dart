// This is a basic Flutter widget test.
//
// To perform an interaction with a widget in your test, use the WidgetTester
// utility in the flutter_test package. For example, you can send tap and scroll
// gestures. You can also use WidgetTester to find child widgets in the widget
// tree, read text, and verify that the values of widget properties are correct.

import 'package:flutter_test/flutter_test.dart';

import 'package:kaalchat/main.dart';

void main() {
  testWidgets('KaalChat app smoke test', (WidgetTester tester) async {
    // Build our app and trigger a frame.
    await tester.pumpWidget(const KaalChatApp());

    // Verify that our app starts with the auth screen
    expect(find.text('KaalChat'), findsOneWidget);
    expect(find.text('Secure messaging with Kaalka encryption'), findsOneWidget);
  });
}
