## windows installation

The latest versions of Windows protect the system against .bat files; therefore, it is necessary to take certain measures

- Place these source files in a directory located in “Program Files.”

- Launch PowerShell and navigate to this directory

- Check to see if the “Zone.Identifier” field appears using this command
    Get-Item .\start_app.bat -Stream *

  This is usually the case when the script is not installed from the Windows application server.

- unlock files

    Get-Item .\start_app.bat -Stream *

- Run the script from this directory just once

- go to startup directory

  WIN + R

  shell:startup

- Create a shortcut to this directory from the start_app.bat file

- Configure the shortcut so that it opens in minimized mode

