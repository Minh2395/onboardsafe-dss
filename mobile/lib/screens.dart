import 'dart:async';

import 'package:flutter/material.dart';

import 'api.dart';

class LoginScreen extends StatefulWidget {
  final VoidCallback onSignedIn;
  const LoginScreen({super.key, required this.onSignedIn});
  @override
  State<LoginScreen> createState() => _LoginState();
}

class _LoginState extends State<LoginScreen> {
  final email = TextEditingController();
  final password = TextEditingController();
  String error = '';

  Future<void> submit() async {
    try {
      await login(email.text.trim(), password.text);
      widget.onSignedIn();
    } catch (e) {
      if (mounted) setState(() => error = '$e');
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('Sign in to DSS')),
    body: Padding(
      padding: const EdgeInsets.all(16),
      child: Column(
        children: [
          TextField(
            controller: email,
            decoration: const InputDecoration(labelText: 'Email'),
          ),
          TextField(
            controller: password,
            obscureText: true,
            decoration: const InputDecoration(labelText: 'Password'),
          ),
          const SizedBox(height: 16),
          FilledButton(onPressed: submit, child: const Text('Sign in')),
          Text(error),
        ],
      ),
    ),
  );
}

class Loader extends StatefulWidget {
  final String path;
  final Widget Function(dynamic data) builder;
  const Loader({super.key, required this.path, required this.builder});
  @override
  State<Loader> createState() => _LoaderState();
}

class _LoaderState extends State<Loader> {
  late Future<dynamic> future = getJson(widget.path);

  Future<void> refresh() async {
    setState(() {
      future = getJson(widget.path);
    });
    try {
      await future;
    } catch (_) {}
  }

  @override
  Widget build(BuildContext context) => FutureBuilder(
    future: future,
    builder: (context, snap) {
      if (snap.connectionState != ConnectionState.done) {
        return const Center(child: CircularProgressIndicator());
      }
      if (snap.hasError) {
        return Center(
          child: TextButton(
            onPressed: refresh,
            child: Text('${snap.error}\nTap to retry'),
          ),
        );
      }
      return RefreshIndicator(
        onRefresh: refresh,
        child: widget.builder(snap.data),
      );
    },
  );
}

class Shell extends StatefulWidget {
  final VoidCallback onSignOut;
  const Shell({super.key, required this.onSignOut});
  @override
  State<Shell> createState() => _ShellState();
}

class _ShellState extends State<Shell> {
  int index = 0;
  static const titles = ['Home', 'Cases Queue', 'Replay', 'Profile'];

  Widget home() => Loader(
    key: const ValueKey('home'),
    path: '/cases',
    builder: (data) {
      final cases = data as List;
      final open = cases.where((c) => c['status'] == 'OPEN').length;
      final highRisk = cases.where((c) => c['score'] >= 70).length;
      return ListView(
        children: [
          ListTile(title: const Text('Open cases'), trailing: Text('$open')),
          ListTile(title: const Text('High risk'), trailing: Text('$highRisk')),
        ],
      );
    },
  );

  Widget queue() => Loader(
    key: const ValueKey('queue'),
    path: '/cases',
    builder: (data) => ListView(
      children: [
        for (final c in data)
          ListTile(
            title: Text(c['title']),
            subtitle: Text('Score ${c['score']}, ${c['status']}'),
            onTap: () => Navigator.push(
              context,
              MaterialPageRoute(builder: (_) => DetailScreen(id: c['id'])),
            ),
          ),
      ],
    ),
  );

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: Text(titles[index])),
    body: switch (index) {
      0 => home(),
      1 => queue(),
      2 => const Replay(),
      _ => Center(
        child: FilledButton(
          onPressed: widget.onSignOut,
          child: const Text('Sign out'),
        ),
      ),
    },
    bottomNavigationBar: NavigationBar(
      selectedIndex: index,
      onDestinationSelected: (i) => setState(() => index = i),
      destinations: const [
        NavigationDestination(icon: Icon(Icons.home), label: 'Home'),
        NavigationDestination(icon: Icon(Icons.list), label: 'Cases Queue'),
        NavigationDestination(icon: Icon(Icons.play_arrow), label: 'Replay'),
        NavigationDestination(icon: Icon(Icons.person), label: 'Profile'),
      ],
    ),
  );
}

class DetailScreen extends StatefulWidget {
  final int id;
  const DetailScreen({super.key, required this.id});
  @override
  State<DetailScreen> createState() => _DetailState();
}

class _DetailState extends State<DetailScreen> {
  final reason = TextEditingController();
  int version = 0;
  String message = '';

  Future<void> decide(String decision) async {
    if (reason.text.trim().length < 5) {
      setState(() => message = 'Reason needs at least 5 characters');
      return;
    }
    try {
      await postJson('/cases/${widget.id}/decisions', {'decision': decision, 'reason': reason.text.trim()});
      if (mounted) setState(() { version++; message = 'Sent for approval'; });
    } catch (e) {
      if (mounted) setState(() => message = '$e');
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: const Text('Application Review')),
        body: Loader(
          key: ValueKey(version),
          path: '/cases/${widget.id}',
          builder: (c) => ListView(padding: const EdgeInsets.all(16), children: [
            Text('${c['title']}', style: const TextStyle(fontSize: 22)),
            Text('Risk score ${c['score']}/100, ${c['status']} (simulated)'),
            const Divider(),
            for (final e in ((c['evidence']['score_points'] ?? {}) as Map).entries)
              ListTile(title: Text('${e.key}'), trailing: Text('+${e.value}')),
            for (final n in c['notes']) Text('${n['decision']}: ${n['reason']}'),
            if (c['status'] == 'OPEN') ...[
              TextField(controller: reason, decoration: const InputDecoration(labelText: 'Reason')),
              for (final d in ['STANDARD', 'EXTRA_CHECK', 'MANUAL_REVIEW'])
                OutlinedButton(onPressed: () => decide(d), child: Text(d)),
            ],
            Text(message),
          ]),
        ),
      );
}

class Replay extends StatefulWidget {
  const Replay({super.key});
  @override
  State<Replay> createState() => _ReplayState();
}

class _ReplayState extends State<Replay> {
  Timer? timer;
  int step = 0;

  void toggle() => setState(() {
    if (timer != null) {
      timer!.cancel();
      timer = null;
    } else {
      timer = Timer.periodic(
        const Duration(seconds: 1),
        (_) => setState(() => step = (step + 1) % 31),
      );
    }
  });

  @override
  void dispose() {
    timer?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Center(
    child: Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        Text('Mock replay, step $step of 30'),
        FilledButton(
          onPressed: toggle,
          child: Text(timer == null ? 'Play' : 'Pause'),
        ),
      ],
    ),
  );
}
