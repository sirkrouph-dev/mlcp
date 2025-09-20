#!/usr/bin/env python3
"""
🚀 Simple MLSCP Protocol Test with Vocabulary

Focused test showing vocabulary integration with Qwen agents.
"""

import asyncio
import time
from datetime import datetime

from mlscp.core.vocabulary import MLSCPVocabulary
from mlscp.core.parser import MLSCPParser
from mlscp.agents.qwen_micro import Qwen2MicroAgent


class SimpleVocabTest:
    def __init__(self):
        self.vocabulary = MLSCPVocabulary(".")
        self.parser = MLSCPParser()
        
        # Load vocabulary
        vocab_dict = self.vocabulary.list_vocabulary()
        print(f"📚 Loaded {len(vocab_dict)} vocabulary entries")
        
        # Create agents
        self.file_agent = Qwen2MicroAgent("file_001", "FileBot", "file_manager")
        self.data_agent = Qwen2MicroAgent("data_001", "DataBot", "data_processor")
        
        # Give agents vocabulary knowledge
        vocab_context = f"""
Available file abbreviations for this project:
{', '.join([f'{abbrev}={path}' for path, abbrev in list(vocab_dict.items())[:10]])}

Use these abbreviations in MLSCP commands. Examples:
- F+ s/m/c/p > + 'content' (create at parser file)
- F~ e/cd > ln10 + 'new line' (modify examples demo)
- V+ config > + 'value' (set variable)
"""
        
        for agent in [self.file_agent, self.data_agent]:
            agent.knowledge_base['vocabulary_context'] = vocab_context
    
    async def test_vocabulary_commands(self):
        """Test basic vocabulary-aware commands"""
        print("\n🧪 Testing Vocabulary-Aware Commands")
        print("=" * 50)
        
        # Get some real abbreviations
        vocab_dict = self.vocabulary.list_vocabulary()
        test_abbrevs = list(vocab_dict.values())[:3]
        
        print(f"Testing with abbreviations: {test_abbrevs}")
        
        # Test command generation
        tasks = [
            f"Create a configuration file",
            f"Modify the parser utility", 
            f"Set a debugging variable"
        ]
        
        for i, task in enumerate(tasks):
            print(f"\n{i+1}. Task: {task}")
            
            try:
                # Generate command
                start_time = time.time()
                command = await self.file_agent.generate_mlscp_command(task)
                gen_time = time.time() - start_time
                
                print(f"   Generated: {command}")
                print(f"   Time: {gen_time:.3f}s")
                
                # Try to parse
                try:
                    parsed = self.parser.parse(command)
                    print(f"   ✅ Parse success: {parsed.get('operation')} on {parsed.get('target')}")
                except Exception as e:
                    print(f"   ⚠️  Parse issue: {e}")
                
            except Exception as e:
                print(f"   ❌ Generation failed: {e}")
    
    async def test_agent_communication(self):
        """Test agents communicating with vocabulary context"""
        print("\n🤝 Testing Agent Communication")
        print("=" * 40)
        
        try:
            # Get a real abbreviation
            vocab_dict = self.vocabulary.list_vocabulary()
            parser_abbrev = None
            for path, abbrev in vocab_dict.items():
                if 'parser.py' in path:
                    parser_abbrev = abbrev
                    break
            
            if parser_abbrev:
                task = f"Update parser file at {parser_abbrev}"
                print(f"Task: {task}")
                
                # DataBot talks to FileBot
                result = await self.data_agent.communicate_with_agent(
                    self.file_agent, task
                )
                
                if result['success']:
                    print(f"✅ Communication successful!")
                    print(f"   Command: {result['command_sent']}")
                    print(f"   Response: {result['response_received']}")
                else:
                    print(f"❌ Communication failed")
            else:
                print("⚠️  No parser abbreviation found")
                
        except Exception as e:
            print(f"❌ Communication error: {e}")
    
    async def show_vocabulary_benefits(self):
        """Demonstrate vocabulary compression benefits"""
        print("\n📊 Vocabulary Compression Benefits")
        print("=" * 40)
        
        stats = self.vocabulary.stats()
        vocab_dict = self.vocabulary.list_vocabulary()
        
        print(f"Original paths vs Abbreviations:")
        for i, (path, abbrev) in enumerate(list(vocab_dict.items())[:5]):
            savings = len(path) - len(abbrev)
            print(f"  {i+1}. {path} → {abbrev} (saved {savings} chars)")
        
        print(f"\nOverall Statistics:")
        print(f"  • Total files: {stats['total_files']}")
        print(f"  • Compression: {stats['avg_compression']}%")
        print(f"  • Total char savings: {stats['total_original_chars'] - stats['total_abbreviated_chars']}")
        print(f"  • Collision rate: {stats['collision_rate']}%")
    
    async def run_test(self):
        """Run the complete test"""
        print("🚀 Simple MLSCP Vocabulary Integration Test")
        print("=" * 60)
        print(f"Started: {datetime.now().strftime('%H:%M:%S')}")
        
        await self.show_vocabulary_benefits()
        await self.test_vocabulary_commands()
        await self.test_agent_communication()
        
        print(f"\n✅ Test completed at {datetime.now().strftime('%H:%M:%S')}")


async def main():
    test = SimpleVocabTest()
    await test.run_test()


if __name__ == "__main__":
    asyncio.run(main())