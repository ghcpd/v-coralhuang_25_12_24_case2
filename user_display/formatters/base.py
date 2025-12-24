from abc import ABC, abstractmethod
import json
from io import StringIO

class Formatter(ABC):
    @abstractmethod
    def format_users(self, users, show_all=True):
        pass

class CompactFormatter(Formatter):
    def format_users(self, users, show_all=True):
        output = StringIO()
        for user in users:
            line = f"ID={user.get('id', 'N/A')} | NAME={user.get('name', '')} | EMAIL={user.get('email', '')} | ROLE={user.get('role', '')} | STATUS={user.get('status', '')} | JOIN_DATE={user.get('join_date', '')} | LAST_LOGIN={user.get('last_login', '')}\n"
            output.write(line)
        if show_all:
            output.write(f"PROCESSED={len(users)}\n")
        return output.getvalue()

class TableFormatter(Formatter):
    def format_users(self, users, show_all=True):
        if not users:
            return "No users"
        output = StringIO()
        headers = ['ID', 'Name', 'Email', 'Role', 'Status', 'Join Date', 'Last Login']
        output.write(' | '.join(headers) + '\n')
        output.write('-' * (sum(len(h) for h in headers) + 3 * (len(headers) - 1)) + '\n')
        for user in users:
            row = [
                str(user.get('id', 'N/A')),
                user.get('name', ''),
                user.get('email', ''),
                user.get('role', ''),
                user.get('status', ''),
                user.get('join_date', ''),
                user.get('last_login', '')
            ]
            output.write(' | '.join(row) + '\n')
        if show_all:
            output.write(f"PROCESSED={len(users)}\n")
        return output.getvalue()

class JsonFormatter(Formatter):
    def format_users(self, users, show_all=True):
        data = {'users': users}
        if show_all:
            data['processed'] = len(users)
        return json.dumps(data, indent=2)