import 'package:flutter/material.dart';

import 'api.dart';
import 'screens.dart';

void main() => runApp(const App());

class App extends StatefulWidget {
  const App({super.key});
  @override
  State<App> createState() => _AppState();
}

class _AppState extends State<App> {
  bool authed = false;

  @override
  void initState() {
    super.initState();
    storage.read(key: 'token').then((t) => setState(() => authed = t != null));
  }

  Future<void> signOut() async {
    await storage.delete(key: 'token');
    setState(() => authed = false);
  }

  @override
  Widget build(BuildContext context) => MaterialApp(
    title: 'DSS',
    theme: ThemeData(colorSchemeSeed: Colors.teal),
    home: authed
        ? Shell(onSignOut: signOut)
        : LoginScreen(onSignedIn: () => setState(() => authed = true)),
  );
}
