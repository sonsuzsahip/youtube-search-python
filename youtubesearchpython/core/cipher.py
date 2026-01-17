import re
import urllib.parse


class CipherDecryptor:
    """YouTube signature cipher decryption without yt-dlp dependency"""
    
    def __init__(self):
        self.cached_funcs = {}
        self.cached_js = None
        self.js_url = None
    
    def extract_function(self, js_code, func_name):
        """Extract a JavaScript function from the player code"""
        func_patterns = [
            r'%s=function\(\w+\)\{[^}]+\}' % re.escape(func_name),
            r'function\s+%s\(\w+\)\{[^}]+\}' % re.escape(func_name),
            r'var\s+%s=\{[^}]+\}' % re.escape(func_name),
        ]
        
        for pattern in func_patterns:
            match = re.search(pattern, js_code)
            if match:
                return match.group(0)
        return None
    
    def parse_cipher_function(self, js_code):
        """Parse the main decipher function"""
        # Find the decipher function name
        decipher_func_patterns = [
            r'\.sig\|\|([a-zA-Z0-9$]+)\(',
            r'([a-zA-Z0-9$]+)\s*=\s*function\(\w+\)\{[^}]*split\(["\']]+\)["\']',
            r'\b[cs]\s*&&\s*[adf]\.set\([^,]+\s*,\s*encodeURIComponent\s*\(\s*([a-zA-Z0-9$]+)\(',
            r'\b[a-zA-Z0-9]+\s*&&\s*[a-zA-Z0-9]+\.set\([^,]+\s*,\s*encodeURIComponent\s*\(\s*([a-zA-Z0-9$]+)\(',
            r'\bc\s*&&\s*a\.set\([^,]+\s*,\s*\([^)]*\)\s*\(\s*([a-zA-Z0-9$]+)\(',
            r'\bc\s*&&\s*[a-zA-Z0-9]+\.set\([^,]+\s*,\s*\([^)]*\)\s*\(\s*([a-zA-Z0-9$]+)\(',
            r'\bc\s*&&\s*[a-zA-Z0-9]+\.set\([^,]+\s*,\s*encodeURIComponent\s*\(\s*([a-zA-Z0-9$]+)\(',
        ]
        
        func_name = None
        for pattern in decipher_func_patterns:
            match = re.search(pattern, js_code)
            if match:
                func_name = match.group(1)
                break
        
        if not func_name:
            # Fallback pattern
            match = re.search(r'([a-zA-Z0-9$]+)\s*=\s*function\(\w+\)\{[^}]*\.split\(["\']["\']', js_code)
            if match:
                func_name = match.group(1)
        
        return func_name
    
    def extract_operations(self, js_code, func_name):
        """Extract transformation operations from JS code"""
        # Find the function body
        func_pattern = r'%s=function\(\w+\)\{([^}]+)\}' % re.escape(func_name)
        match = re.search(func_pattern, js_code)
        
        if not match:
            func_pattern = r'function\s+%s\(\w+\)\{([^}]+)\}' % re.escape(func_name)
            match = re.search(func_pattern, js_code)
        
        if not match:
            return []
        
        func_body = match.group(1)
        
        # Extract helper object name
        helper_match = re.search(r'([a-zA-Z0-9$]+)\.', func_body)
        if not helper_match:
            return []
        
        helper_name = helper_match.group(1)
        
        # Extract helper object
        helper_pattern = r'var\s+%s=\{([^}]+)\}' % re.escape(helper_name)
        helper_obj_match = re.search(helper_pattern, js_code)
        
        if not helper_obj_match:
            return []
        
        helper_obj = helper_obj_match.group(1)
        
        # Parse operations
        operations = []
        lines = func_body.split(';')
        
        for line in lines:
            # Reverse operation
            if '.reverse(' in line:
                operations.append(('reverse', None))
            # Slice operation
            elif '.splice(' in line:
                match = re.search(r'\.splice\(0?,(\d+)\)', line)
                if match:
                    operations.append(('splice', int(match.group(1))))
            # Swap operation
            else:
                match = re.search(r'\.(\w+)\([^,]+,(\d+)\)', line)
                if match:
                    method_name = match.group(1)
                    index = int(match.group(2))
                    
                    # Check if it's a swap operation in helper object
                    swap_pattern = r'%s:function\([^,]+,[^)]+\)\{[^}]*var\s+\w+=\w+\[0\]' % re.escape(method_name)
                    if re.search(swap_pattern, helper_obj):
                        operations.append(('swap', index))
        
        return operations
    
    def decrypt_signature(self, signature, operations):
        """Apply operations to decrypt signature"""
        sig_list = list(signature)
        
        for op, value in operations:
            if op == 'reverse':
                sig_list.reverse()
            elif op == 'splice':
                sig_list = sig_list[value:]
            elif op == 'swap':
                if value < len(sig_list):
                    sig_list[0], sig_list[value] = sig_list[value], sig_list[0]
        
        return ''.join(sig_list)
    
    def extract_n_function(self, js_code):
        """Extract the n-parameter decipher function"""
        # Various patterns to find n-function
        patterns = [
            r'\.get\("n"\)\)&&\(b=([a-zA-Z0-9$]+)(?:\[(\d+)\])?',
            r'&&\(b=([a-zA-Z0-9$]+)(?:\[(\d+)\])?\([a-z]\)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, js_code)
            if match:
                func_name = match.group(1)
                return self.extract_function(js_code, func_name)
        
        return None
    
    def decrypt_n_param(self, n_param, js_code):
        """Decrypt the n parameter to prevent throttling"""
        # This is complex and requires executing JavaScript
        # For now, we'll return the original n parameter
        # In production, you might want to use a JS interpreter
        return n_param
