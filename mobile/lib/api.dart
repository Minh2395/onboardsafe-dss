import 'dart:convert';

import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:http/http.dart' as http;

const baseUrl = String.fromEnvironment(
  'API_URL',
  defaultValue: 'http://10.0.2.2:8000/api/v1',
);
const storage = FlutterSecureStorage();

Future<dynamic> getJson(String path) async {
  final token = await storage.read(key: 'token');
  final res = await http
      .get(
        Uri.parse('$baseUrl$path'),
        headers: {'Authorization': 'Bearer $token'},
      )
      .timeout(const Duration(seconds: 10));
  if (res.statusCode != 200)
    throw Exception('Request failed (${res.statusCode})');
  return jsonDecode(utf8.decode(res.bodyBytes));
}

Future<void> login(String email, String password) async {
  final res = await http
      .post(
        Uri.parse('$baseUrl/auth/login'),
        body: {'username': email, 'password': password},
      )
      .timeout(const Duration(seconds: 10));
  if (res.statusCode != 200) throw Exception('Sign in failed');
  await storage.write(
    key: 'token',
    value: jsonDecode(res.body)['access_token'],
  );
}

Future<void> postJson(String path, Map<String, dynamic> body) async {
  final token = await storage.read(key: 'token');
  final res = await http.post(Uri.parse('$baseUrl$path'),
      headers: {'Authorization': 'Bearer $token', 'Content-Type': 'application/json'},
      body: jsonEncode(body)).timeout(const Duration(seconds: 10));
  if (res.statusCode != 200) throw Exception('Request failed (${res.statusCode})');
}
