# ========================================================================
# Copyright 2027 Emory University
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
# ========================================================================

__author__ = 'Jinho D. Choi'

import re

PATTERN = r"'(?:[sdmt]|ll|ve|re)| ?[^\W\d_]+| ?\d+| ?(?:[^\s\w]|_)+|\s+(?!\S)|\s+"


def pre_tokenize(text: str) -> list[str]:
    return re.findall(PATTERN, text)


if __name__ == '__main__':
    text = "The students' idea wasn't bad: 25 votes!"

    # Regular Expressions
    print(re.findall(r'[aeiou]', text))
    print(re.findall(r'\d+', text))
    print(re.findall(r'\w+', text))
    print(re.findall(r'\w+|[^\w\s]', text))

    # Matches and Groups
    title = re.compile(r'M[rs]\.')
    sentence = 'Here are Mr. and Ms. Wayne.'
    print(title.match(sentence))
    print(title.search(sentence))
    for m in title.finditer(sentence): print(m.group(), m.start(), m.end())
    print(title.sub('Dr.', sentence))

    email = re.compile(r'([\w.]+)@(\w+(?:\.\w+)+)')
    m = email.search('Send your question to jane.doe@cs.emory.edu, please.')
    print(m.group())
    print(m.group(1), m.group(2))
    print(email.findall('a@emory.edu and b@gatech.edu'))

    # Text Chunks
    print(pre_tokenize(text))
    print(pre_tokenize('def f(x):\n    return x'))
    print(''.join(pre_tokenize(text)) == text)
