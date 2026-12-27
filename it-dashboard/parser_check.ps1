# Zweite Pruefung nach command_check.py: Zerlegt PowerShell-Text mit dem Parser dieses Computers und fuehrt nichts davon aus.
# Eingabe (stdin, JSON): texte, befehle, methoden, typen. Ausgabe: OK oder die erste Stelle, die nicht nur liest. Was hier nicht ausdruecklich steht, zaehlt als nicht gelesen.
$ErrorActionPreference = 'Stop'
try {
  [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
  $strom = New-Object IO.StreamReader ([Console]::OpenStandardInput()), (New-Object System.Text.UTF8Encoding $false)
  $ein = $strom.ReadToEnd() | ConvertFrom-Json
  function Menge($liste) { $m = New-Object 'Collections.Generic.HashSet[string]' ([StringComparer]::OrdinalIgnoreCase); foreach ($x in $liste) { [void]$m.Add([string]$x) }; , $m }
  $befehle = Menge $ein.befehle; $methoden = Menge $ein.methoden; $typen = Menge $ein.typen
  $arten = Menge @('ScriptBlockAst','NamedBlockAst','StatementBlockAst','PipelineAst','PipelineChainAst','CommandAst','CommandParameterAst','CommandExpressionAst','StringConstantExpressionAst','ExpandableStringExpressionAst','ConstantExpressionAst',
    'VariableExpressionAst','MemberExpressionAst','InvokeMemberExpressionAst','IndexExpressionAst','BinaryExpressionAst','UnaryExpressionAst','ParenExpressionAst','SubExpressionAst','ArrayExpressionAst','ArrayLiteralAst','HashtableAst','ScriptBlockExpressionAst',
    'ConvertExpressionAst','TypeConstraintAst','TypeExpressionAst','AssignmentStatementAst','IfStatementAst','ForEachStatementAst','ForStatementAst','WhileStatementAst','DoWhileStatementAst','DoUntilStatementAst','SwitchStatementAst','TryStatementAst','CatchClauseAst',
    'ReturnStatementAst','ThrowStatementAst','ExitStatementAst','BreakStatementAst','ContinueStatementAst','FunctionDefinitionAst','ParamBlockAst','ParameterAst','AttributeAst','NamedAttributeArgumentAst','FileRedirectionAst','MergingRedirectionAst','TernaryExpressionAst')
  function Pruefe($text) {
    if ($text -match '(?i)(?:^|[^\w$.-])(?:using|configuration|workflow|class|enum|data|dynamicparam)(?![\w-])\s' -or $text -match '(?i)#requires') { return 'keyword' }  # vor dem Zerlegen: Manches davon laedt schon beim Lesen Module
    $token = $null; $fehler = $null
    $baum = [System.Management.Automation.Language.Parser]::ParseInput($text, [ref]$token, [ref]$fehler)
    if ($fehler.Count) { return 'syntax' }
    $eigene = Menge @()
    $alle = @($baum.FindAll({ $true }, $true))
    foreach ($n in $alle) { if ($n.GetType().Name -eq 'FunctionDefinitionAst') { if ($n.IsWorkflow -or $n.IsFilter -or $n.Name -notmatch '^\w[\w-]*$' -or $befehle.Contains($n.Name)) { return "function $($n.Name)" }; [void]$eigene.Add($n.Name) } }
    foreach ($n in $alle) {
      $art = $n.GetType().Name
      if (-not $arten.Contains($art)) { return $art }
      if ($n.PSObject.Properties['Background'] -and $n.Background) { return 'background' }
      switch ($art) {
        'CommandAst' {
          $name = $n.GetCommandName()
          if ([string]$n.InvocationOperator -ne 'Unknown' -or -not $name) { return 'call' }
          $kurz = $name -replace '(?i)\.exe$', ''
          if ($name -eq 'sc') { return 'sc' }
          if (-not $befehle.Contains($kurz) -and -not $eigene.Contains($kurz)) { return $name }
          if ($kurz -in 'foreach-object', 'foreach', '%') {
            foreach ($x in @($n.CommandElements)[1..99]) { if ($x -and -not ($x.GetType().Name -eq 'ScriptBlockExpressionAst' -or ($x.GetType().Name -eq 'CommandParameterAst' -and $x.ParameterName -in 'Process', 'Begin', 'End' -and -not $x.Argument))) { return 'foreach' } }
          }
        }
        'FileRedirectionAst' { if (-not ($n.Location.GetType().Name -eq 'VariableExpressionAst' -and $n.Location.VariablePath.UserPath -eq 'null')) { return 'redirection' } }
        'InvokeMemberExpressionAst' {
          if ($n.Member.GetType().Name -ne 'StringConstantExpressionAst') { return 'member' }
          if ($n.PSObject.Properties['GenericTypeArguments'] -and $n.GenericTypeArguments) { return 'generic' }
          if ($n.Static) { if ($n.Expression.GetType().Name -ne 'TypeExpressionAst') { return 'static' }; if ($n.Expression.TypeName.FullName -match '(?i)environment$' -and $n.Member.Value -notmatch '(?i)^get') { return $n.Member.Value } }
          elseif (-not $methoden.Contains($n.Member.Value)) { return $n.Member.Value }
        }
        'MemberExpressionAst' { if ($n.Static -and $n.Expression.GetType().Name -ne 'TypeExpressionAst') { return 'static' }; if ($n.Member.GetType().Name -ne 'StringConstantExpressionAst') { return 'member' } }
        { $_ -in 'TypeExpressionAst', 'TypeConstraintAst' } { if ($n.TypeName.IsGeneric -or -not $typen.Contains(($n.TypeName.FullName -replace '\[\]$', ''))) { return "[$($n.TypeName.FullName)]" } }
        'AttributeAst' { if ($n.TypeName.FullName -notin 'Parameter', 'CmdletBinding') { return "[$($n.TypeName.FullName)]" } }
        'BinaryExpressionAst' { if ([string]$n.Operator -eq 'As' -and $n.Right.GetType().Name -ne 'TypeExpressionAst') { return 'as' } }
        'UnaryExpressionAst' { if ([string]$n.TokenKind -match 'PlusPlus|MinusMinus' -and ($n.Child.GetType().Name -ne 'VariableExpressionAst' -or $n.Child.VariablePath.IsDriveQualified)) { return 'assignment' } }
        'AssignmentStatementAst' {
          $offen = New-Object Collections.Stack; $offen.Push($n.Left)
          while ($offen.Count) {  # nur eigene Variablen: $a, $a[0], [int]$a, $a, $b
            $z = $offen.Pop()
            switch ($z.GetType().Name) {
              'VariableExpressionAst' { $v = $z.VariablePath; if ($v.IsDriveQualified -or $v.IsGlobal -or $v.IsScript) { return 'assignment' } }
              'IndexExpressionAst' { $offen.Push($z.Target) }
              'ConvertExpressionAst' { $offen.Push($z.Child) }
              'AttributedExpressionAst' { $offen.Push($z.Child) }
              'ArrayLiteralAst' { foreach ($e in $z.Elements) { $offen.Push($e) } }
              'MemberExpressionAst' { return 'property' }
              default { return 'assignment' }
            }
          }
        }
        'ForEachStatementAst' { if ($n.Variable.VariablePath.IsDriveQualified) { return 'assignment' } }
      }
    }
    return ''
  }
  foreach ($text in $ein.texte) { $was = Pruefe ([string]$text); if ($was) { "NEIN $was"; exit 0 } }
  'OK'
} catch { "FEHLER $($_.Exception.Message)" }
