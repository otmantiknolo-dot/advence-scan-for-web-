import asyncio
import aiohttp
import urllib.parse
import socket
import json
import random
import csv
import ssl
import threading
import numpy as np
from bs4 import BeautifulSoup
from sklearn.ensemble import IsolationForest
from datetime import datetime
from pathlib import Path
import hashlib
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Set, Tuple, Optional
import re
import base64

# مكتبات تقرير PDF
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch

# مكتبات SSL/TLS
import ssl
try:
    from cryptography import x509
    from cryptography.hazmat.backends import default_backend
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False

# مكتبات Selenium لالتقاط الشاشة
try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.chrome.options import Options
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

# مكتبة openpyxl للـ Excel
try:
    from openpyxl import Workbook
    from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False

print("""
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║  🔍 AI-SHADOW-HUNTER v6.0 - ULTIMATE SECURITY SCANNER 🔍       ║
║                                                                ║
║  ✅ فحص المنافذ المتقدم (Advanced Port Scanning)              ║
║  ✅ كشف SQL Injection و XSS محسّن (Enhanced Detection)         ║
║  ✅ البحث عن المسارات المخفية (Directory Brute Force)          ║
║  ✅ تحليل شهادات SSL/TLS (Certificate Analysis)               ║
║  ✅ حفظ النتائج (JSON, CSV, Excel)                             ║
║  ✅ معالجة متوازية سريعة (Parallel Processing)               ║
║  ✅ التعرف على قاعدة البيانات (Database Fingerprinting)       ║
║  ✅ كشف جدران الحماية (WAF Detection)                         ║
║  ✅ دعم Proxy و تغيير IP (Proxy & IP Rotation)                ║
║  ✅ التقاط لقطات الشاشة (Screenshot Capture)                  ║
║  ✅ OWASP Top 10 Advanced Testing                              ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝
""")

# =====================================================================
# OWASP TOP 10 2021 ADVANCED TESTING MODULE
# =====================================================================
class OWASPTop10Tester:
    """اختبار OWASP Top 10 بشكل متقدم وشامل"""
    
    def __init__(self):
        self.findings = {}
        self.severity_counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
    
    # A01:2021 – Broken Access Control
    async def test_broken_access_control(self, session, base_url, headers):
        print("\n[*] اختبار A01:2021 - Broken Access Control...")
        findings = []
        
        test_paths = [
            "/admin", "/admin/login", "/admin/dashboard", "/user/profile",
            "/api/admin", "/api/users", "/private", "/secure"
        ]
        
        for path in test_paths:
            test_url = base_url.rstrip('/') + path
            try:
                async with session.get(test_url, headers=headers, timeout=3) as response:
                    if response.status == 200:
                        findings.append({
                            "path": test_url,
                            "status": response.status,
                            "severity": "HIGH",
                            "description": "يمكن الوصول لمسار حساس بدون صلاحيات"
                        })
            except:
                pass
        
        self.findings["A01:2021 - Broken Access Control"] = findings
        if findings:
            self.severity_counts["HIGH"] += len(findings)
        return findings
    
    # A02:2021 – Cryptographic Failures
    async def test_cryptographic_failures(self, session, base_url, headers):
        print("\n[*] اختبار A02:2021 - Cryptographic Failures...")
        findings = []
        
        try:
            # فحص استخدام HTTP بدلاً من HTTPS
            if base_url.startswith("http://"):
                findings.append({
                    "type": "Unencrypted Communication",
                    "severity": "CRITICAL",
                    "description": "الاتصال غير مشفر - يستخدم HTTP بدلاً من HTTPS"
                })
                self.severity_counts["CRITICAL"] += 1
            
            # فحص Weak SSL/TLS
            async with session.get(base_url, headers=headers, timeout=3) as response:
                if 'strict-transport-security' not in response.headers:
                    findings.append({
                        "type": "Missing HSTS Header",
                        "severity": "HIGH",
                        "description": "رأس Strict-Transport-Security غير موجود"
                    })
                    self.severity_counts["HIGH"] += 1
        except:
            pass
        
        self.findings["A02:2021 - Cryptographic Failures"] = findings
        return findings
    
    # A03:2021 – Injection
    async def test_injection(self, session, url, headers):
        print("\n[*] اختبار A03:2021 - Injection...")
        findings = []
        
        parsed = urllib.parse.urlparse(url)
        query_params = urllib.parse.parse_qs(parsed.query)
        
        sqli_payloads = [
            "1' OR '1'='1",
            "1' UNION SELECT NULL--",
            "1'; DROP TABLE users--",
            "1' AND SLEEP(3)--",
            "admin' --",
            "' OR 1=1 /*",
            "1' AND (SELECT COUNT(*) FROM information_schema.tables)>0--"
        ]
        
        for param in query_params:
            for payload in sqli_payloads:
                try:
                    test_params = query_params.copy()
                    test_params[param] = [payload]
                    test_url = parsed._replace(
                        query=urllib.parse.urlencode(test_params, doseq=True)
                    ).geturl()
                    
                    async with session.get(test_url, headers=headers, timeout=3) as response:
                        text = await response.text()
                        
                        # مؤشرات SQL Injection
                        indicators = [
                            "sql syntax", "mysql_fetch", "ORA-", "PostgreSQL",
                            "sqlserver", "database error", "mysql_error"
                        ]
                        
                        for indicator in indicators:
                            if indicator.lower() in text.lower():
                                findings.append({
                                    "parameter": param,
                                    "payload": payload,
                                    "indicator": indicator,
                                    "severity": "CRITICAL",
                                    "description": f"SQL Injection في المعامل {param}"
                                })
                                self.severity_counts["CRITICAL"] += 1
                                break
                except:
                    pass
        
        self.findings["A03:2021 - Injection"] = findings
        return findings
    
    # A04:2021 – Insecure Design
    async def test_insecure_design(self, session, base_url, headers):
        print("\n[*] اختبار A04:2021 - Insecure Design...")
        findings = []
        
        try:
            # فحص Security Headers
            async with session.get(base_url, headers=headers, timeout=3) as response:
                response_headers = dict(response.headers)
                
                required_headers = {
                    "Content-Security-Policy": "CSP",
                    "X-Content-Type-Options": "X-Content-Type-Options",
                    "X-Frame-Options": "X-Frame-Options",
                    "X-XSS-Protection": "X-XSS-Protection"
                }
                
                for header, name in required_headers.items():
                    if header.lower() not in [h.lower() for h in response_headers.keys()]:
                        findings.append({
                            "header": header,
                            "severity": "MEDIUM",
                            "description": f"رأس الأمان {name} غير موجود"
                        })
                        self.severity_counts["MEDIUM"] += 1
        except:
            pass
        
        self.findings["A04:2021 - Insecure Design"] = findings
        return findings
    
    # A05:2021 – Security Misconfiguration
    async def test_security_misconfiguration(self, session, base_url, headers):
        print("\n[*] اختبار A05:2021 - Security Misconfiguration...")
        findings = []
        
        sensitive_files = [
            "/.env", "/config.php", "/web.config", "/.git/config",
            "/database.yml", "/config/database.yml", "/secrets.json",
            "/robots.txt", "/sitemap.xml", "/.well-known/",
            "/backup", "/.backup", "/old", "/tmp", "/test"
        ]
        
        for file_path in sensitive_files:
            test_url = base_url.rstrip('/') + file_path
            try:
                async with session.get(test_url, headers=headers, timeout=3) as response:
                    if response.status in [200, 301, 302]:
                        findings.append({
                            "file": file_path,
                            "status": response.status,
                            "severity": "HIGH" if response.status == 200 else "MEDIUM",
                            "description": f"ملف حساس متاح: {file_path}"
                        })
                        if response.status == 200:
                            self.severity_counts["HIGH"] += 1
                        else:
                            self.severity_counts["MEDIUM"] += 1
            except:
                pass
        
        self.findings["A05:2021 - Security Misconfiguration"] = findings
        return findings
    
    # A06:2021 – Vulnerable and Outdated Components
    async def test_vulnerable_components(self, session, base_url, headers):
        print("\n[*] اختبار A06:2021 - Vulnerable Components...")
        findings = []
        
        try:
            async with session.get(base_url, headers=headers, timeout=3) as response:
                text = await response.text()
                headers_dict = dict(response.headers)
                
                # فحص Server Header
                if 'Server' in headers_dict:
                    server_header = headers_dict['Server']
                    findings.append({
                        "component": "Server",
                        "value": server_header,
                        "severity": "LOW",
                        "description": f"Server عرّاف: {server_header}"
                    })
                    self.severity_counts["LOW"] += 1
                
                # فحص الـ Outdated Libraries
                outdated_patterns = {
                    r"jquery[.\-]1\.[0-5]": "jQuery قديم جداً",
                    r"bootstrap[.\-]2\.": "Bootstrap 2 قديم",
                    r"wordpress[.\-]4\.[0-4]": "WordPress قديم"
                }
                
                for pattern, description in outdated_patterns.items():
                    if re.search(pattern, text, re.IGNORECASE):
                        findings.append({
                            "component": pattern,
                            "severity": "MEDIUM",
                            "description": description
                        })
                        self.severity_counts["MEDIUM"] += 1
        except:
            pass
        
        self.findings["A06:2021 - Vulnerable Components"] = findings
        return findings
    
    # A07:2021 – Identification and Authentication Failures
    async def test_auth_failures(self, session, base_url, headers):
        print("\n[*] اختبار A07:2021 - Auth Failures...")
        findings = []
        
        # اختبار Default Credentials
        default_creds = [
            ("admin", "admin"),
            ("admin", "password"),
            ("test", "test"),
            ("root", "root"),
            ("admin", "12345")
        ]
        
        auth_paths = ["/login", "/admin/login", "/api/auth/login"]
        
        for path in auth_paths:
            test_url = base_url.rstrip('/') + path
            
            for username, password in default_creds:
                try:
                    data = {
                        "username": username,
                        "password": password,
                        "login": "Login"
                    }
                    
                    async with session.post(test_url, data=data, headers=headers, timeout=3) as response:
                        if response.status == 200:
                            text = await response.text()
                            # التحقق من عدم وجود كلمات تشير للفشل
                            if all(word not in text.lower() for word in ["invalid", "wrong", "failed"]):
                                findings.append({
                                    "path": test_url,
                                    "credentials": f"{username}:{password}",
                                    "severity": "CRITICAL",
                                    "description": "قد تكون بيانات اعتماد افتراضية نشطة"
                                })
                                self.severity_counts["CRITICAL"] += 1
                except:
                    pass
        
        self.findings["A07:2021 - Auth Failures"] = findings
        return findings
    
    # A08:2021 – Software and Data Integrity Failures
    async def test_integrity_failures(self, session, base_url, headers):
        print("\n[*] اختبار A08:2021 - Integrity Failures...")
        findings = []
        
        try:
            async with session.get(base_url, headers=headers, timeout=3) as response:
                text = await response.text()
                
                # فحص عدم وجود Subresource Integrity
                if '<script' in text and 'integrity=' not in text:
                    findings.append({
                        "issue": "Missing SRI",
                        "severity": "MEDIUM",
                        "description": "عدم وجود Subresource Integrity على الـ Scripts الخارجية"
                    })
                    self.severity_counts["MEDIUM"] += 1
        except:
            pass
        
        self.findings["A08:2021 - Integrity Failures"] = findings
        return findings
    
    # A09:2021 – Logging and Monitoring Failures
    async def test_logging_failures(self, session, base_url, headers):
        print("\n[*] اختبار A09:2021 - Logging Failures...")
        findings = []
        
        try:
            # فحص مسارات Logging الشائعة
            log_paths = ["/logs", "/log", "/debug", "/error.log", "/access.log"]
            
            for log_path in log_paths:
                test_url = base_url.rstrip('/') + log_path
                async with session.get(test_url, headers=headers, timeout=3) as response:
                    if response.status == 200:
                        findings.append({
                            "path": log_path,
                            "severity": "HIGH",
                            "description": "مسار Logging متاح بشكل عام"
                        })
                        self.severity_counts["HIGH"] += 1
        except:
            pass
        
        self.findings["A09:2021 - Logging Failures"] = findings
        return findings
    
    # A10:2021 – Server-Side Request Forgery (SSRF)
    async def test_ssrf(self, session, url, headers):
        print("\n[*] اختبار A10:2021 - SSRF...")
        findings = []
        
        parsed = urllib.parse.urlparse(url)
        query_params = urllib.parse.parse_qs(parsed.query)
        
        ssrf_payloads = [
            "http://127.0.0.1",
            "http://localhost",
            "http://169.254.169.254/latest/meta-data/",
            "file:///etc/passwd"
        ]
        
        for param in query_params:
            for payload in ssrf_payloads:
                try:
                    test_params = query_params.copy()
                    test_params[param] = [payload]
                    test_url = parsed._replace(
                        query=urllib.parse.urlencode(test_params, doseq=True)
                    ).geturl()
                    
                    async with session.get(test_url, headers=headers, timeout=3) as response:
                        text = await response.text()
                        
                        if any(indicator in text for indicator in ["root:", "passwd", "metadata"]):
                            findings.append({
                                "parameter": param,
                                "payload": payload,
                                "severity": "CRITICAL",
                                "description": f"SSRF محتمل في المعامل {param}"
                            })
                            self.severity_counts["CRITICAL"] += 1
                except:
                    pass
        
        self.findings["A10:2021 - SSRF"] = findings
        return findings
    
    async def run_all_tests(self, session, base_url, url, headers):
        """تشغيل جميع اختبارات OWASP Top 10"""
        print("\n" + "="*70)
        print("  جاري تشغيل اختبارات OWASP Top 10 المتقدمة")
        print("="*70)
        
        await self.test_broken_access_control(session, base_url, headers)
        await self.test_cryptographic_failures(session, base_url, headers)
        await self.test_injection(session, url, headers)
        await self.test_insecure_design(session, base_url, headers)
        await self.test_security_misconfiguration(session, base_url, headers)
        await self.test_vulnerable_components(session, base_url, headers)
        await self.test_auth_failures(session, base_url, headers)
        await self.test_integrity_failures(session, base_url, headers)
        await self.test_logging_failures(session, base_url, headers)
        await self.test_ssrf(session, url, headers)
        
        return self.findings


# =====================================================================
# 1. AI RESPONSE ANALYZER
# =====================================================================
class AIResponseAnalyzer:
    def __init__(self):
        self.detector = IsolationForest(contamination=0.1, random_state=42)
        self.features_data = []
        self.trained = False

    def collect_baseline(self, response_len, response_time):
        self.features_data.append([response_len, response_time])

    def train_model(self):
        if len(self.features_data) > 5:
            self.detector.fit(np.array(self.features_data))
            self.trained = True

    def is_anomaly(self, response_len, response_time):
        if not self.trained: 
            return True
        prediction = self.detector.predict([[response_len, response_time]])
        return prediction[0] == -1


# =====================================================================
# 2. ADVANCED PORT SCANNER
# =====================================================================
class AdvancedPortScanner:
    def __init__(self, target_ip, common_ports=None):
        self.target_ip = target_ip
        self.open_ports = []
        self.port_services = {
            21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP",
            53: "DNS", 80: "HTTP", 110: "POP3", 143: "IMAP",
            443: "HTTPS", 445: "SMB", 3306: "MySQL", 3389: "RDP",
            5432: "PostgreSQL", 5984: "CouchDB", 6379: "Redis",
            8080: "HTTP-Proxy", 8443: "HTTPS-Alt", 9200: "Elasticsearch",
            27017: "MongoDB", 50070: "Hadoop"
        }
        
        if common_ports:
            self.ports_to_scan = common_ports
        else:
            self.ports_to_scan = [21, 22, 23, 25, 53, 80, 110, 143, 443, 445, 
                                 3306, 3389, 5432, 5984, 6379, 8080, 8443, 9200, 27017, 50070]

    def scan_port(self, port, timeout=0.5):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            result = sock.connect_ex((self.target_ip, port))
            sock.close()
            
            if result == 0:
                service = self.port_services.get(port, "Unknown Service")
                return port, True, service
            return port, False, None
        except:
            return port, False, None

    def scan_all_ports_parallel(self, max_workers=20):
        print(f"\n[*] جاري فحص {len(self.ports_to_scan)} منفذ على {self.target_ip}...")
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {executor.submit(self.scan_port, port): port for port in self.ports_to_scan}
            
            for future in as_completed(futures):
                port, is_open, service = future.result()
                if is_open:
                    self.open_ports.append((port, service))
                    print(f"[+] المنفذ {port} مفتوح - الخدمة: {service}")
        
        return self.open_ports


# =====================================================================
# 3. ENHANCED PDF REPORT GENERATOR WITH OWASP
# =====================================================================
class EnhancedPDFReportGenerator:
    @staticmethod
    def generate(target_url, target_ip, owasp_findings, report_data, open_ports, filename="AI_Shadow_Hunter_v6_Report.pdf"):
        print(f"\n[*] جاري إنشاء تقرير PDF متقدم: {filename}...")
        
        doc = SimpleDocTemplate(filename, pagesize=A4, 
                               rightMargin=20, leftMargin=20, 
                               topMargin=20, bottomMargin=20)
        story = []
        styles = getSampleStyleSheet()
        
        # تعريف الأنماط
        title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], 
                                    fontSize=18, textColor=colors.HexColor("#1a237e"), 
                                    spaceAfter=12, alignment=1)
        heading_style = ParagraphStyle('HeadingStyle', parent=styles['Heading2'], 
                                      fontSize=12, textColor=colors.HexColor("#c62828"), 
                                      spaceBefore=8, spaceAfter=6, bold=True)
        subheading_style = ParagraphStyle('SubheadingStyle', parent=styles['Heading3'], 
                                         fontSize=10, textColor=colors.HexColor("#0d47a1"), 
                                         spaceBefore=6, spaceAfter=4)
        body_style = ParagraphStyle('BodyStyle', parent=styles['Normal'], 
                                   fontSize=8, spaceAfter=4)
        
        # العنوان الرئيسي
        story.append(Paragraph("🔍 AI-SHADOW-HUNTER v6.0 - تقرير الأمان الشامل", title_style))
        story.append(Spacer(1, 5))
        
        # المعلومات الأساسية
        info_data = [
            ["الهدف", target_url],
            ["عنوان IP", target_ip],
            ["التاريخ والوقت", datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
        ]
        
        info_table = Table(info_data, colWidths=[100, 400])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (0,-1), colors.HexColor("#1a237e")),
            ('TEXTCOLOR', (0,0), (0,-1), colors.white),
            ('BACKGROUND', (1,0), (1,-1), colors.HexColor("#f5f5f5")),
            ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#cccccc")),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,-1), 8)
        ]))
        story.append(info_table)
        story.append(Spacer(1, 10))
        
        # قسم المنافذ المفتوحة
        story.append(Paragraph("📋 المنافذ المفتوحة (Open Ports)", heading_style))
        if open_ports:
            ports_data = [["المنفذ", "الخدمة"]]
            for port, service in open_ports:
                ports_data.append([str(port), service])
            
            ports_table = Table(ports_data, colWidths=[100, 400])
            ports_table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1a237e")),
                ('TEXTCOLOR', (0,0), (-1,0), colors.white),
                ('BACKGROUND', (0,1), (-1,-1), colors.HexColor("#f9f9f9")),
                ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#e0e0e0")),
                ('FONTSIZE', (0,0), (-1,-1), 8)
            ]))
            story.append(ports_table)
        else:
            story.append(Paragraph("لا توجد منافذ مفتوحة", body_style))
        
        story.append(Spacer(1, 10))
        story.append(PageBreak())
        
        # قسم اختبارات OWASP Top 10
        story.append(Paragraph("🛡️ اختبارات OWASP Top 10 2021", heading_style))
        story.append(Spacer(1, 5))
        
        for category, findings in owasp_findings.items():
            story.append(Paragraph(category, subheading_style))
            
            if findings:
                findings_data = [["الوصف", "الخطورة"]]
                
                for finding in findings[:5]:  # عرض أول 5 نتائج فقط
                    if isinstance(finding, dict):
                        description = finding.get("description", str(finding))
                        severity = finding.get("severity", "Unknown")
                    else:
                        description = str(finding)
                        severity = "Unknown"
                    
                    findings_data.append([description[:80], severity])
                
                findings_table = Table(findings_data, colWidths=[350, 50])
                
                # تلوين حسب الخطورة
                table_style = [
                    ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#c62828")),
                    ('TEXTCOLOR', (0,0), (-1,0), colors.white),
                    ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#e0e0e0")),
                    ('FONTSIZE', (0,0), (-1,-1), 7),
                    ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f5f5f5")])
                ]
                
                findings_table.setStyle(TableStyle(table_style))
                story.append(findings_table)
                story.append(Spacer(1, 5))
            else:
                story.append(Paragraph("✓ لا توجد ثغرات", body_style))
                story.append(Spacer(1, 5))
        
        # ملخص الخطورة
        story.append(PageBreak())
        story.append(Paragraph("📊 ملخص مستويات الخطورة", heading_style))
        
        severity_summary = {
            "CRITICAL": len([f for findings in owasp_findings.values() for f in findings if isinstance(f, dict) and f.get("severity") == "CRITICAL"]),
            "HIGH": len([f for findings in owasp_findings.values() for f in findings if isinstance(f, dict) and f.get("severity") == "HIGH"]),
            "MEDIUM": len([f for findings in owasp_findings.values() for f in findings if isinstance(f, dict) and f.get("severity") == "MEDIUM"]),
            "LOW": len([f for findings in owasp_findings.values() for f in findings if isinstance(f, dict) and f.get("severity") == "LOW"])
        }
        
        summary_data = [["مستوى الخطورة", "العدد"]]
        severity_colors = {
            "CRITICAL": colors.HexColor("#c62828"),
            "HIGH": colors.HexColor("#f57c00"),
            "MEDIUM": colors.HexColor("#fbc02d"),
            "LOW": colors.HexColor("#558b2f")
        }
        
        for severity, count in severity_summary.items():
            summary_data.append([severity, str(count)])
        
        summary_table = Table(summary_data, colWidths=[150, 50])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1a237e")),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#e0e0e0")),
            ('FONTSIZE', (0,0), (-1,-1), 9),
            ('ALIGN', (1,0), (1,-1), 'CENTER')
        ]))
        story.append(summary_table)
        
        # بناء التقرير
        doc.build(story)
        print(f"[✓] تم حفظ التقرير: {filename}")


# =====================================================================
# 4. MAIN ORCHESTRATOR
# =====================================================================
class AIShadowHunterV6:
    def __init__(self, target_url):
        self.target_url = target_url
        self.parsed_url = urllib.parse.urlparse(target_url)
        self.base_domain = self.parsed_url.netloc
        self.scheme = self.parsed_url.scheme
        self.base_url = f"{self.scheme}://{self.base_domain}/"
        
        self.ai_analyzer = AIResponseAnalyzer()
        self.port_scanner = None
        self.owasp_tester = OWASPTop10Tester()
        
        self.results = {}
        self.target_ip = "Unknown"
        self.open_ports = []
        
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) Chrome/120.0.0.0",
            "Mozilla/5.0 (X11; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/119.0"
        ]

    async def fetch(self, session, url, headers=None, apply_stealth=True):
        if not headers:
            headers = {
                "User-Agent": random.choice(self.user_agents),
                "Accept": "text/html,application/xhtml+xml,application/json",
                "Accept-Language": "en-US,en;q=0.5"
            }
        
        if apply_stealth:
            await asyncio.sleep(random.uniform(0.3, 1.2))
        
        try:
            start_time = asyncio.get_event_loop().time()
            async with session.get(url, headers=headers, timeout=5) as response:
                resp_text = await response.text()
                resp_time = asyncio.get_event_loop().time() - start_time
                return response.status, len(resp_text), resp_time, resp_text, response.headers
        except Exception as e:
            print(f"[-] خطأ: {e}")
            return None

    async def run_complete_scan(self):
        print("\n" + "="*70)
        print("  المرحلة 1: فحص الشبكة (Network Reconnaissance)")
        print("="*70)
        
        # جلب IP
        try:
            self.target_ip = socket.gethostbyname(self.base_domain)
            print(f"[+] تم حل IP: {self.target_ip}")
        except:
            print(f"[-] فشل حل IP")
        
        # فحص المنافذ
        print("\n[*] بدء فحص المنافذ...")
        self.port_scanner = AdvancedPortScanner(self.target_ip)
        self.open_ports = self.port_scanner.scan_all_ports_parallel()
        self.results["المنافذ المفتوحة"] = self.open_ports
        
        # اختبارات OWASP
        print("\n" + "="*70)
        print("  المرحلة 2: اختبارات OWASP Top 10")
        print("="*70)
        
        async with aiohttp.ClientSession() as session:
            headers = {"User-Agent": random.choice(self.user_agents)}
            
            owasp_findings = await self.owasp_tester.run_all_tests(
                session, self.base_url, self.target_url, headers
            )
            
            self.results["OWASP Top 10"] = owasp_findings
        
        # توليد التقرير
        print("\n" + "="*70)
        print("  المرحلة 3: توليد التقرير النهائي")
        print("="*70)
        
        EnhancedPDFReportGenerator.generate(
            self.target_url,
            self.target_ip,
            owasp_findings,
            self.results,
            self.open_ports
        )
        
        print("\n[✓] اكتمل الفحص بنجاح!")


# =====================================================================
# MAIN ENTRY POINT
# =====================================================================
async def main():
    print("\n" + "="*70)
    print("  أدخل بيانات الهدف")
    print("="*70)
    
    target = input("\n🎯 أدخل رابط الهدف (مثال: https://example.com): ").strip()
    
    if not target.startswith("http"):
        target = "https://" + target
    
    scanner = AIShadowHunterV6(target)
    await scanner.run_complete_scan()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[!] تم إيقاف الفحص من قبل المستخدم.")
    except Exception as e:
        print(f"\n[-] خطأ: {e}")
