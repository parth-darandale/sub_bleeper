import os
import re
import json


class SubtitleCensor:
    """Subtitle censor with profanity dictionary from JSON."""
    
    def __init__(self, dict_file='profanity_dict.json'):
        """Initialize the subtitle censor with profanity dictionary from JSON."""
        self.custom_words = {}
        self.profanity_dict = {}
        self.regex_pattern = None
        
        # Load dictionary from JSON file
        if os.path.exists(dict_file):
            self._load_dict_from_json(dict_file)
        else:
            print(f"⚠️ Warning: {dict_file} not found in current folder")

    def _load_dict_from_json(self, dict_file):
        """Load profanity dictionary from JSON file."""
        try:
            with open(dict_file, 'r') as f:
                self.profanity_dict = json.load(f)
        except Exception as e:
            print(f"❌ Error loading {dict_file}: {e}")

    def _build_pattern(self):
        """Build a case-insensitive regex pattern from all censored words."""
        all_words = {**self.profanity_dict, **self.custom_words}
        if not all_words:
            self.regex_pattern = None
            return

        escaped_words = [re.escape(word) for word in all_words.keys()]
        escaped_words.sort(key=len, reverse=True)
        pattern = r'\b(' + '|'.join(escaped_words) + r')\b'
        self.regex_pattern = re.compile(pattern, re.IGNORECASE)

    def censor_text(self, text):
        """Censor text using the profanity dictionary."""
        if not self.regex_pattern:
            self._build_pattern()
        
        if not self.regex_pattern:
            return text

        def replace_word(match):
            original_word = match.group(0).lower()
            all_words = {**self.profanity_dict, **self.custom_words}
            for key, value in all_words.items():
                if key.lower() == original_word:
                    return value
            return match.group(0)

        return self.regex_pattern.sub(replace_word, text)

    def censor_subtitle_file(self, input_file, output_file=None, grammar_checker=None):
        """
        ✅ Read an .srt file, optionally apply grammar corrections, 
        then censor words, and write to output file.
        
        Args:
            input_file (str): Path to input SRT file
            output_file (str, optional): Path to output file. Defaults to input_file_processed.srt
            grammar_checker (GrammarChecker, optional): Grammar checker for corrections (optional)
        
        Returns:
            tuple: (success: bool, message: str)
        """
        if not os.path.exists(input_file):
            return False, f"❌ File not found: {input_file}"
        
        if not input_file.lower().endswith('.srt'):
            return False, f"❌ Not an .srt file: {input_file}"
        
        if not self.profanity_dict and not self.custom_words:
            return False, "❌ No profanity dictionary loaded!"
        
        if output_file is None:
            base_name = os.path.splitext(input_file)[0]
            output_file = f"{base_name}_processed.srt"

        try:
            # Read file line-by-line to preserve SRT format
            with open(input_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            processed_lines = []
            grammar_corrections_count = 0
            profanity_censored_count = 0
            
            for line in lines:
                # STEP 1: Apply grammar correction ONLY if grammar_checker is available
                if grammar_checker and grammar_checker.available:
                    corrected_line, error = grammar_checker.improve_subtitle(line)
                    if error is None and corrected_line is not None:
                        if line.strip() != corrected_line.strip():
                            grammar_corrections_count += 1
                        line = corrected_line
                
                # STEP 2: Apply profanity censoring (PRIMARY)
                before_censor = line
                line = self.censor_text(line)
                if before_censor != line:
                    profanity_censored_count += 1
                
                processed_lines.append(line)
            
            # Write the processed content to output file
            with open(output_file, 'w', encoding='utf-8') as f:
                f.writelines(processed_lines)
            
            # Build result message
            message = f"✅ Saved: {output_file}"
            message += f"\n   🔤 Profanity censored: {profanity_censored_count}"
            
            # Add grammar stats if grammar checker was used
            if grammar_checker and grammar_checker.available and grammar_corrections_count > 0:
                message += f"\n   📊 Grammar corrections: {grammar_corrections_count}"
            
            return True, message
        
        except Exception as e:
            return False, f"❌ Error: {e}"

    def censor_all_srt_files(self, folder='.', grammar_checker=None):
        """
        ✅ Find and censor all .srt files in folder.
        
        Args:
            folder (str): Folder path containing SRT files
            grammar_checker (GrammarChecker, optional): Grammar checker instance (optional)
        
        Returns:
            tuple: (success: bool, results: str)
        """
        srt_files = [f for f in os.listdir(folder) if f.lower().endswith('.srt')]
        
        if not srt_files:
            return False, f"❌ No .srt files found in {folder}"
        
        if not self.profanity_dict and not self.custom_words:
            return False, "❌ No profanity dictionary loaded!"
        
        results = []
        total_grammar = 0
        total_profanity = 0
        
        for srt_file in srt_files:
            full_path = os.path.join(folder, srt_file)
            # Pass grammar_checker to processing
            success, msg = self.censor_subtitle_file(
                full_path,
                grammar_checker=grammar_checker
            )
            results.append(f"{srt_file}: {msg}")
            
            # Extract counts from message
            try:
                if "Profanity censored:" in msg:
                    profanity_count = int(msg.split("Profanity censored: ")[1].split("\n")[0])
                    total_profanity += profanity_count
                
                if "Grammar corrections:" in msg:
                    grammar_count = int(msg.split("Grammar corrections: ")[1])
                    total_grammar += grammar_count
            except:
                pass
        
        result_text = "\n".join(results)
        
        # Add summary
        result_text += f"\n\n📊 Batch Processing Summary:"
        result_text += f"\n   Files processed: {len(srt_files)}"
        result_text += f"\n   Total profanity censored: {total_profanity}"
        
        if total_grammar > 0:
            result_text += f"\n   Total grammar corrections: {total_grammar}"
        
        return True, result_text

    def add_custom_word(self, original, censored):
        """Add a custom word pair."""
        self.custom_words[original.lower()] = censored
        self._build_pattern()
        return f"✅ Added: '{original}' → '{censored}'"

    def get_stats(self):
        """Get dictionary statistics."""
        return len(self.profanity_dict), len(self.custom_words)


class GrammarChecker:
    """
    Simple built-in grammar checker - Pure Python, NO external dependencies!
    
    Fixes common subtitle grammar issues:
    - Subject-verb agreement ("i is" → "i am")
    - Common typos ("teh" → "the")
    - Capitalization issues
    - Basic punctuation
    
    IMPORTANT: This is OPTIONAL - use only if you need grammar checking.
    For speed and stability, just censor without this!
    """
    
    def __init__(self):
        """Initialize built-in grammar checker."""
        self.available = True  # Always available - pure Python!
        self.last_error = None
        print("✅ Grammar checker ready! (built-in, pure Python, NO dependencies)")
        
        # Simple grammar fix rules
        self.grammar_rules = [
            # Subject-verb agreement
            (r'\bi\s+is\b', 'I am', re.IGNORECASE),
            (r'\bi\s+are\b', 'I am', re.IGNORECASE),
            (r'\byou\s+am\b', 'you are', re.IGNORECASE),
            (r'\the\s+are\b', 'he is', re.IGNORECASE),
            (r'\she\s+are\b', 'she is', re.IGNORECASE),
            (r'\bit\s+are\b', 'it is', re.IGNORECASE),
            (r'\bwe\s+is\b', 'we are', re.IGNORECASE),
            (r'\bthey\s+is\b', 'they are', re.IGNORECASE),
            
            # Common typos
            (r'\bteh\b', 'the', re.IGNORECASE),
            (r'\btha\b', 'the', re.IGNORECASE),
            (r'\bwoudl\b', 'would', re.IGNORECASE),
            (r'\bshoudl\b', 'should', re.IGNORECASE),
            (r'\bcoudl\b', 'could', re.IGNORECASE),
            (r'\brecieve\b', 'receive', re.IGNORECASE),
            (r'\boccured\b', 'occurred', re.IGNORECASE),
            (r'\bwoudnt\b', "wouldn't", re.IGNORECASE),
            (r'\bshouldnt\b', "shouldn't", re.IGNORECASE),
            
            # "There" vs "Their" vs "They're"
            (r'\bthere\s+going\b', "they're going", re.IGNORECASE),
            (r'\bthere\s+is\b', "there is", re.IGNORECASE),
            
            # Basic article usage
            (r'\ban\s+([aeiou])', r'an \1', re.IGNORECASE),  # Keep "an" before vowels
            (r'\ba\s+([aeiou])', r'an \1', re.IGNORECASE),   # Fix "a" before vowels
            
            # Extra spaces
            (r'\s+', ' ', 0),  # Multiple spaces to single
        ]

    def _extract_text_from_subtitle(self, subtitle_line):
        """Extract plain text from HTML-formatted subtitle."""
        # Remove all HTML tags
        text = re.sub(r'<[^>]+>', '', subtitle_line)
        return text.strip()

    def _wrap_text_with_html(self, original_line, corrected_text):
        """Put corrected text back into original HTML structure."""
        # Extract the HTML structure
        opening_tags = re.match(r'^(<[^>]*>)+', original_line)
        closing_tags = re.search(r'(<\/[^>]*>)+$', original_line)
        
        if opening_tags and closing_tags:
            opening = opening_tags.group(0)
            closing = closing_tags.group(0)
            return opening + corrected_text + closing
        else:
            return corrected_text

    def check_grammar(self, text):
        """
        Check grammar of subtitle text using built-in rules.
        
        Returns:
            tuple: (is_correct: bool or None, feedback_or_corrected: str)
        """
        if not self.available:
            return None, f"❌ Grammar checker unavailable: {self.last_error}"
        
        try:
            # Extract plain text from HTML
            plain_text = self._extract_text_from_subtitle(text)
            
            if len(plain_text.strip()) < 5:
                return True, "Text too short to check"
            
            # Try simple grammar fixes
            corrected = plain_text
            issues_found = 0
            
            for pattern, replacement, flags in self.grammar_rules:
                matches = list(re.finditer(pattern, corrected, flags))
                if matches:
                    corrected = re.sub(pattern, replacement, corrected, flags=flags)
                    issues_found += len(matches)
            
            if issues_found == 0:
                return True, "✅ Text looks correct!"
            else:
                feedback = f"Found {issues_found} potential issues and suggested corrections"
                return False, feedback
        
        except Exception as e:
            return None, str(e)

    def improve_subtitle(self, text):
        """
        Correct subtitle text using built-in grammar rules.
        Preserves HTML formatting.
        
        Returns:
            tuple: (corrected_text or None, error_or_none: str or None)
        """
        if not self.available:
            return None, f"❌ Grammar checker unavailable: {self.last_error}"
        
        try:
            # Extract plain text from HTML
            plain_text = self._extract_text_from_subtitle(text)
            
            if len(plain_text.strip()) < 5:
                return text, None  # Return original if too short
            
            # Apply grammar fixes
            corrected = plain_text
            original_corrected = corrected
            
            for pattern, replacement, flags in self.grammar_rules:
                corrected = re.sub(pattern, replacement, corrected, flags=flags)
            
            # If no change, return original
            if corrected.lower().strip() == original_corrected.lower().strip():
                return text, None
            
            # Put corrected text back into HTML structure
            result = self._wrap_text_with_html(text, corrected)
            
            return result, None
        
        except Exception as e:
            return None, str(e)


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*70)
    print("🎬 Subtitle Censor - FINAL BACKEND (PURE PYTHON!)")
    print("="*70 + "\n")
    
    # Initialize censor (this always works)
    print("📖 Initializing profanity filter...")
    censor = SubtitleCensor('profanity_dict.json')
    
    # Grammar is optional but always available (pure Python!)
    print("🤖 Initializing grammar checker...")
    grammar = GrammarChecker()
    
    # Show stats
    built_in, custom = censor.get_stats()
    print(f"\n✅ Profanity Dictionary: {built_in} built-in words + {custom} custom words")
    print("✅ Grammar Checker: ACTIVE (built-in rules, pure Python)")
    
    print("\n" + "="*70)
    print("READY TO USE:")
    print("="*70)
    print("\n1️⃣ FAST PROCESSING (censoring only):")
    print("   success, msg = censor.censor_subtitle_file('movie.srt')")
    
    print("\n2️⃣ WITH GRAMMAR (censoring + simple grammar fixes):")
    print("   success, msg = censor.censor_subtitle_file(")
    print("       'movie.srt',")
    print("       grammar_checker=grammar")
    print("   )")
    
    print("\n" + "="*70)
    print("✅ Backend Ready! NO external dependencies needed!")
    print("="*70 + "\n")