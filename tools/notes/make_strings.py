"""Writes the eng and rus string tables (rus in Windows-1251)."""
import pathlib
ROWS = [
 ("pda_btn_expand_notes", "Notes", "Заметки"),
 ("expn_notes", "My notes", "Мои заметки"),
 ("expn_note_empty", "No notes yet", "Заметок пока нет"),
 ("expn_note_empty_text", "You have not written any notes. Press New note, or open the notes window with its hotkey.", "Вы ещё не сделали ни одной заметки. Нажмите «Новая заметка» или откройте окно заметок горячей клавишей."),
 ("expn_edit", "Edit", "Изменить"),
 ("expn_new", "New note", "Новая заметка"),
 ("expn_ui_title", "PDA Notes", "Заметки КПК"),
 ("expn_ui_new_note", "New note", "Заметка +"),
 ("expn_ui_new_section", "New section", "Раздел +"),
 ("expn_ui_name", "Name", "Название"),
 ("expn_ui_section", "Section", "Раздел"),
 ("expn_ui_no_section", "No section", "Без раздела"),
 ("expn_ui_text", "Note", "Текст"),
 ("expn_ui_unnamed", "(unnamed)", "(без названия)"),
 ("expn_ui_delete_note", "Delete note", "Удалить заметку"),
 ("expn_ui_delete_section", "Delete section, keep notes", "Удалить раздел, заметки оставить"),
 ("expn_ui_delete_section_start", "Delete section", "Удалить раздел"),
 ("expn_ui_delete_all", "Delete section with its notes", "Удалить раздел вместе с заметками"),
 ("expn_ui_confirm", "Confirm delete", "Удалить"),
 ("expn_ui_cancel", "Cancel", "Отмена"),
 ("expn_ui_empty", "Select a note or create a new one.", "Выберите заметку или создайте новую."),
 ("expn_ui_esc", "Esc - close (press twice while typing)", "Esc - закрыть (при наборе текста нажмите дважды)"),
 ("expn_ui_closed", "Press Esc to return to the game.", "Нажмите Esc, чтобы вернуться в игру."),
 ("ui_mcm_menu_expand_pda_notes", "PDA Notes", "Заметки КПК"),
 ("ui_mcm_expand_pda_notes_title", "PDA Notes by Expand", "Заметки КПК от Expand"),
 ("ui_mcm_expand_pda_notes_hotkey", "PDA Notes: open the notes window", "Заметки КПК: открыть окно заметок"),
 ("ui_mcm_expand_pda_notes_hotkey_desc", "Opens the notes window over the game, inventory or PDA. Close it with Esc.", "Открывает окно заметок поверх игры, инвентаря или КПК. Закрывается клавишей Esc."),
 ("ui_mcm_expand_pda_notes_mac_app", "App in the PDA launcher", "Приложение в меню КПК"),
 ("ui_mcm_expand_pda_notes_mac_app_desc", "Adds a Notes app to the PDA app launcher. Needs a mod with the launcher, such as Fatal Error.", "Добавляет приложение «Заметки» в меню приложений КПК. Нужен мод с этим меню, например Fatal Error."),
 ("ui_mcm_expand_pda_notes_encyclopedia", "Notes in the PDA encyclopedia", "Заметки в энциклопедии КПК"),
 ("ui_mcm_expand_pda_notes_encyclopedia_desc", "Adds a My notes category where you can read your notes and open one for editing.", "Добавляет раздел «Мои заметки», где можно читать заметки и открывать их для правки."),
 ("ui_mcm_expand_pda_notes_pause", "Pause the game while notes are open", "Пауза, пока открыты заметки"),
 ("ui_mcm_expand_pda_notes_pause_desc", "When off, the Zone keeps running while you write and your character cannot move.", "Если выключено, Зона живёт своей жизнью, пока вы пишете, а персонаж не может двигаться."),
]
root = pathlib.Path(__file__).resolve().parents[2] / "src/40 PDA Notes/gamedata/configs/text"
for col, lang in ((1, "eng"), (2, "rus")):
    body = "".join(f'\t<string id="{r[0]}">\n\t\t<text>{r[col]}</text>\n\t</string>\n' for r in ROWS)
    xml = f'<?xml version="1.0" encoding="windows-1251"?>\n<string_table>\n{body}</string_table>\n'
    (root / lang / "ui_st_expand_pda_notes.xml").write_bytes(xml.replace("\n", "\r\n").encode("cp1251"))
