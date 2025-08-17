#!/usr/bin/env python3
"""
易 (Yi) - 基于易经64卦的深奥编程语言解释器
"""

import sys
import random
import time
import math
import os

# 定义卦象到指令的映射 (使用6位二进制，从下到上)
# 1表示阳爻(---)，0表示阴爻(- -)
HEXAGRAMS = {
    # 用6位二进制表示卦象，从低位到高位(从下到上)
    '111111': ('乾', 'start/initialize'),    # 63
    '001111': ('姤', 'push 0'),              # 15
    '101111': ('遁', 'push 1'),              # 47
    '011111': ('否', 'duplicate'),           # 31
    '110111': ('观', 'swap'),                # 55
    '000111': ('剥', 'output'),              # 7
    '100111': ('晋', 'input'),               # 39
    '010111': ('大有', 'pop'),               # 23
    '111011': ('豫', 'add'),                 # 59
    '001011': ('震', 'subtract'),            # 11
    '101011': ('归妹', 'multiply'),          # 43
    '011011': ('丰', 'divide'),              # 27
    '110011': ('复', 'modulo'),              # 51
    '000011': ('无妄', 'jump'),              # 3
    '100011': ('明夷', 'jump if zero'),      # 35
    '010011': ('贲', 'jump if not zero'),    # 19
    '111101': ('大壮', 'rotate stack'),      # 61
    '001101': ('大过', 'reverse stack'),     # 13
    '101101': ('鼎', 'store memory'),        # 45
    '011101': ('恒', 'load memory'),         # 29
    '110101': ('升', 'compare'),             # 53
    '000101': ('讼', 'negate'),              # 5
    '100101': ('困', 'bitwise and'),         # 37
    '010101': ('未济', 'bitwise or'),        # 21
    '111001': ('解', 'bitwise xor'),         # 57
    '001001': ('涣', 'bitwise not'),         # 9
    '101001': ('节', 'left shift'),          # 41
    '011001': ('中孚', 'right shift'),       # 25
    '110001': ('小过', 'random'),            # 49
    '000001': ('旅', 'length'),              # 1
    '100001': ('睽', 'string operation'),    # 33
    '010001': ('履', 'I/O operation'),       # 17
    '111110': ('夬', 'function call'),       # 62
    '001110': ('需', 'return'),              # 14
    '101110': ('小畜', 'create array'),      # 46
    '011110': ('大畜', 'array access'),      # 30
    '110110': ('泰', 'array assign'),        # 54
    '000110': ('同人', 'print'),             # 6
    '100110': ('大壮', 'println'),           # 38
    '010110': ('临', 'read file'),           # 22
    '111010': ('损', 'write file'),          # 60
    '001010': ('节', 'execute'),             # 10
    '101010': ('中孚', 'eval'),              # 42
    '011010': ('归妹', 'clone'),             # 26
    '110010': ('丰', 'clear'),               # 50
    '000010': ('离', 'debug'),               # 2
    '100010': ('噬嗑', 'system'),            # 34
    '010010': ('随', 'sleep'),               # 18
    '111100': ('革', 'clock'),               # 56
    '001100': ('益', 'input number'),        # 12
    '101100': ('鼎', 'output number'),       # 44
    '011100': ('屯', 'increment'),           # 28
    '110100': ('蒙', 'decrement'),           # 52
    '000100': ('坎', 'negate'),              # 4
    '100100': ('既济', 'absolute'),          # 36
    '010100': ('颐', 'power'),               # 20
    '111000': ('颐', 'sqrt'),                # 56
    '001000': ('谦', 'log'),                 # 8
    '101000': ('蹇', 'sin'),                 # 40
    '011000': ('解', 'cos'),                 # 24
    '110000': ('升', 'tan'),                 # 48
    '000000': ('坤', 'stop/terminate'),      # 0
}

class YiInterpreter:
    def __init__(self):
        self.stack = []
        self.memory = {}
        self.pc = 0  # 程序计数器
        self.input_mode = False
        self.input_prompt = ""
        
    def parse_hexagram_line(self, line):
        """
        解析一行卦象
        """
        original_line = line
        # 移除注释部分
        if '#' in line:
            line = line[:line.index('#')]
            
        line = line.strip()
        print(f"处理行: '{original_line.strip()}' -> '{line}'")
        if not line:
            print("  空行，跳过")
            return None
            
        # 将可视化符号转换为二进制表示
        # --- 表示阳爻(1)，- - 表示阴爻(0)
        # 从下到上(文件中从上到下)排列
        if '---' in line or '- -' in line:
            # 转换为二进制字符串
            binary = line.replace('---', '1').replace('- -', '0').replace(' ', '')
            print(f"  转换为二进制: '{binary}'")
            if len(binary) == 6:
                # 不再反转，因为映射表本身就是从下到上的
                result = binary
                print(f"  结果: '{result}'")
                return result
            else:
                print(f"  二进制长度不正确: {len(binary)}")
        else:
            print("  不包含卦象符号")
                
        return None
        
    def load_program(self, filename):
        """
        从文件加载程序
        """
        # 获取绝对路径
        abs_path = os.path.abspath(filename)
        print(f"尝试加载文件: {abs_path}")
        
        # 检查文件是否存在
        if not os.path.exists(abs_path):
            raise FileNotFoundError(f"文件 '{abs_path}' 不存在")
            
        try:
            with open(abs_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except UnicodeDecodeError as e:
            print(f"UTF-8编码读取失败: {e}")
            # 如果UTF-8失败，尝试使用GBK编码
            try:
                with open(abs_path, 'r', encoding='gbk') as f:
                    lines = f.readlines()
            except UnicodeDecodeError as e:
                raise UnicodeDecodeError(f"无法解码文件内容，尝试了UTF-8和GBK编码: {e}")
        
        program = []
        input_data = []
        
        for i, line in enumerate(lines):
            # 显示原始行内容
            print(f"读取第{i+1}行: {repr(line)}")
            
            # 先检查是否是纯注释行
            stripped_line = line.strip()
            if stripped_line.startswith('#') or not stripped_line:
                print("  纯注释或空行，跳过")
                continue
                
            hexagram = self.parse_hexagram_line(line)
            if hexagram:
                program.append(hexagram)
                print(f"  识别为卦象: {hexagram}")
            elif stripped_line and not stripped_line.startswith('#'):
                # 这是输入数据，移除行尾的换行符，但保留其他内容
                input_data.append(stripped_line.rstrip('\n\r'))
                print(f"  识别为输入数据: '{stripped_line}'")
                
        return program, input_data
        
    def execute(self, program, input_data):
        """
        执行程序
        """
        print(f"开始执行程序，共 {len(program)} 行卦象，{len(input_data)} 行输入数据")
        self.pc = 0
        input_index = 0
        
        while self.pc < len(program):
            if self.pc < 0 or self.pc >= len(program):
                print(f"错误: 程序计数器超出范围: {self.pc}")
                return
                
            hexagram = program[self.pc]
            if hexagram in HEXAGRAMS:
                name, instruction = HEXAGRAMS[hexagram]
                print(f"执行第{self.pc+1}行: {name} ({instruction})")
                
                # 特殊处理输入指令
                if instruction == 'input' or instruction == 'input number':
                    if input_index < len(input_data):
                        self.execute_input_instruction(instruction, input_data[input_index])
                        input_index += 1
                    else:
                        self.execute_input_instruction(instruction, None)
                    self.pc += 1
                else:
                    result = self.execute_instruction(instruction, program)
                    if result is None:  # 程序终止
                        break
                    elif isinstance(result, int):  # 跳转
                        print(f"跳转到第{result+1}行")
                        self.pc = result
                    else:
                        self.pc += 1
            else:
                print(f"未知卦象: {hexagram}")
                self.pc += 1
                
    def execute_input_instruction(self, instruction, input_value):
        """
        执行输入指令
        """
        if instruction == 'input':
            if input_value is not None:
                self.stack.append(input_value)
                print(f"输入值: {input_value}")
            else:
                val = input("输入值: ")
                self.stack.append(val)
        elif instruction == 'input number':
            if input_value is not None:
                try:
                    val = int(input_value)
                except ValueError:
                    try:
                        val = float(input_value)
                    except ValueError:
                        val = 0
                self.stack.append(val)
                print(f"输入数字: {val}")
            else:
                val = input("输入数字: ")
                try:
                    val = int(val)
                except ValueError:
                    try:
                        val = float(val)
                    except ValueError:
                        val = 0
                self.stack.append(val)
        
    def execute_instruction(self, instruction, program):
        """
        执行单个指令，返回新的程序计数器值或特殊值
        返回 None 表示程序终止
        返回整数表示跳转到的行号
        返回其他值表示正常执行下一行
        """
        print(f"执行指令: {instruction}, 当前栈: {self.stack}")
        if instruction == 'stop/terminate':
            print("遇到终止指令")
            return None
        elif instruction == 'start/initialize':
            # 初始化指令，可以用于初始化栈或其他状态
            print("执行初始化指令")
            pass
        elif instruction == 'push 0':
            self.stack.append(0)
        elif instruction == 'push 1':
            self.stack.append(1)
        elif instruction == 'output':
            if self.stack:
                val = self.stack.pop()
                print(f"输出: {val}")
        elif instruction == 'output number':
            if self.stack:
                val = self.stack.pop()
                print(f"输出数字: {val}")
        elif instruction == 'print':
            if self.stack:
                val = self.stack.pop()
                print(val, end='')
        elif instruction == 'println':
            if self.stack:
                val = self.stack.pop()
                print(val)
            else:
                print()
        elif instruction == 'add':
            if len(self.stack) >= 2:
                b = self.stack.pop()
                a = self.stack.pop()
                try:
                    if isinstance(a, str) or isinstance(b, str):
                        result = str(a) + str(b)
                    else:
                        result = a + b
                    self.stack.append(result)
                except:
                    self.stack.append(str(a) + str(b))
        elif instruction == 'subtract':
            if len(self.stack) >= 2:
                b = self.stack.pop()
                a = self.stack.pop()
                try:
                    self.stack.append(a - b)
                except:
                    self.stack.append(0)
        elif instruction == 'multiply':
            if len(self.stack) >= 2:
                b = self.stack.pop()
                a = self.stack.pop()
                try:
                    self.stack.append(a * b)
                except:
                    self.stack.append(0)
        elif instruction == 'divide':
            if len(self.stack) >= 2:
                b = self.stack.pop()
                a = self.stack.pop()
                try:
                    if b != 0:
                        self.stack.append(a // b if isinstance(a, int) and isinstance(b, int) else a / b)
                    else:
                        self.stack.append(0)
                except:
                    self.stack.append(0)
        elif instruction == 'pop':
            if self.stack:
                self.stack.pop()
        elif instruction == 'duplicate':
            if self.stack:
                self.stack.append(self.stack[-1])
        elif instruction == 'swap':
            if len(self.stack) >= 2:
                self.stack[-1], self.stack[-2] = self.stack[-2], self.stack[-1]
        elif instruction == 'clear':
            self.stack = []
        elif instruction == 'random':
            self.stack.append(random.randint(0, 100))
        elif instruction == 'increment':
            if self.stack:
                try:
                    val = self.stack.pop()
                    self.stack.append(val + 1)
                except:
                    self.stack.append(0)
        elif instruction == 'decrement':
            if self.stack:
                try:
                    val = self.stack.pop()
                    self.stack.append(val - 1)
                except:
                    self.stack.append(0)
        elif instruction == 'negate':
            if self.stack:
                try:
                    val = self.stack.pop()
                    self.stack.append(-val)
                except:
                    self.stack.append(0)
        elif instruction == 'absolute':
            if self.stack:
                try:
                    val = self.stack.pop()
                    self.stack.append(abs(val))
                except:
                    self.stack.append(0)
        elif instruction == 'sqrt':
            if self.stack:
                try:
                    val = self.stack.pop()
                    self.stack.append(math.sqrt(val) if val >= 0 else 0)
                except:
                    self.stack.append(0)
        elif instruction == 'clock':
            self.stack.append(int(time.time()))
        elif instruction == 'jump if zero':
            # 这个指令需要特殊处理，检查栈顶是否为0
            if self.stack and len(self.stack) > 0 and self.stack[-1] == 0:
                # 从栈中获取跳转地址
                if len(self.stack) >= 2:
                    addr = self.stack.pop()  # 弹出地址
                    self.stack.pop()  # 弹出用于比较的值
                    if 0 <= addr < len(program):
                        return addr
                else:
                    # 默认行为：跳转到下一行
                    return self.pc + 2
            else:
                # 不满足条件，弹出比较值
                if self.stack:
                    self.stack.pop()
        elif instruction == 'jump if not zero':
            # 这个指令需要特殊处理，检查栈顶是否非0
            if self.stack and len(self.stack) > 0 and self.stack[-1] != 0:
                # 从栈中获取跳转地址
                if len(self.stack) >= 2:
                    addr = self.stack.pop()  # 弹出地址
                    self.stack.pop()  # 弹出用于比较的值
                    if 0 <= addr < len(program):
                        return addr
                else:
                    # 默认行为：跳转到下一行
                    return self.pc + 2
            else:
                # 不满足条件，弹出比较值
                if self.stack:
                    self.stack.pop()
        elif instruction == 'jump':
            # 无条件跳转
            if self.stack:
                addr = self.stack.pop()
                if 0 <= addr < len(program):
                    return addr
            # 默认行为：跳转到下一行
            return self.pc + 2
        elif instruction == 'rotate stack':
            # 旋转栈: 将栈底元素移到栈顶
            if len(self.stack) > 1:
                bottom = self.stack.pop(0)
                self.stack.append(bottom)
        elif instruction == 'reverse stack':
            # 反转栈中所有元素的顺序
            self.stack.reverse()
        elif instruction == 'bitwise xor':
            # 按位异或运算
            if len(self.stack) >= 2:
                b = self.stack.pop()
                a = self.stack.pop()
                try:
                    self.stack.append(a ^ b)
                except:
                    self.stack.append(0)
        elif instruction == 'compare':
            # 比较栈顶两个元素
            if len(self.stack) >= 2:
                b = self.stack.pop()
                a = self.stack.pop()
                try:
                    if a > b:
                        self.stack.append(1)
                    elif a < b:
                        self.stack.append(-1)
                    else:
                        self.stack.append(0)
                except:
                    self.stack.append(0)
        elif instruction == 'store memory':
            # 存储到内存: 从栈中弹出值和地址，存储到内存中
            if len(self.stack) >= 2:
                value = self.stack.pop()
                addr = self.stack.pop()
                try:
                    addr = int(addr)
                    self.memory[addr] = value
                except (ValueError, TypeError):
                    pass
        elif instruction == 'load memory':
            # 从内存加载: 从栈中弹出地址，从内存中加载值并推入栈
            if self.stack:
                addr = self.stack.pop()
                try:
                    addr = int(addr)
                    if addr in self.memory:
                        self.stack.append(self.memory[addr])
                    else:
                        self.stack.append(0)
                except (ValueError, TypeError):
                    self.stack.append(0)
        else:
            print(f"未实现的指令: {instruction}")
            
        return "continue"  # 继续执行下一行

def main():
    if len(sys.argv) < 2:
        print("易语言解释器 (Yi Language Interpreter)")
        print("=" * 40)
        print("用法: yi.exe <程序文件>")
        print("示例: yi.exe hello.yi")
        print("      yi.exe C:\\path\\to\\program.yi")
        print("      yi.exe ..\\folder\\program.yi")
        print("\n示例程序:")
        print("# 这是一个简单的加法程序")
        print("--- --- --- --- --- ---  # 乾卦 - 初始化")
        print("--- - - --- --- --- ---  # 遁卦 - 推入 1")
        print("--- - - --- --- --- ---  # 遁卦 - 推入 1")
        print("--- --- --- - - --- ---  # 豫卦 - 加法")
        print("--- --- - - - - - - ---  # 剥卦 - 输出")
        print("- - - - - - - - - - - -  # 坤卦 - 结束")
        print("\n更多信息请查看list.md文档")
        input("\n按回车键退出...")
        return
        
    # 获取程序文件路径
    program_file = sys.argv[1]
    
    # 检查文件扩展名，如果未提供则尝试添加.yi扩展名
    if not program_file.endswith('.yi'):
        potential_file = program_file + '.yi'
        if os.path.exists(potential_file):
            program_file = potential_file
        else:
            program_file = potential_file  # 保持原逻辑，即使文件不存在也添加扩展名
    
    print(f"程序文件: {program_file}")
    
    interpreter = YiInterpreter()
    try:
        program, input_data = interpreter.load_program(program_file)
        print(f"加载程序，共 {len(program)} 行卦象")
        print(f"加载输入数据，共 {len(input_data)} 行")
        interpreter.execute(program, input_data)
        print("程序执行完毕")
    except FileNotFoundError as e:
        print(f"错误: {e}")
    except UnicodeDecodeError as e:
        print(f"文件编码错误: {e}")
    except Exception as e:
        print(f"执行错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()